import torch
import torchvision
from torchvision import transforms
from torch.utils.data import TensorDataset, DataLoader
import os
import numpy as np
import random
from torch import nn
import json
import statistics
import math

import argparse
from fed_common import *
from divide_dataset import N_list

# Create the argument parser.
parser = argparse.ArgumentParser(description="KMNIST Hinge Backdoor MyAgg")

# Add two arguments.
parser.add_argument('bnum', type=int, help='Number of bad nodes')
parser.add_argument('bper', type=int, help='Percentage of bad samples')

# Parse command-line arguments.
args = parser.parse_args()

tar = 1

torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

bad_node = args.bnum
bad_percent = args.bper/100
population = list(range(100))
bad_list = random.sample(population, bad_node)

print('myagg&','bad_node=',bad_node,',bad_percent=',bad_percent)

epsilon_G = 0.002  # 0.01-0.5
delta_G = 0.001
G = 1
T = 200
K = 75 # randomly selected trainers for drawing noise
N_wd_min = 200
sigma_squa = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K*K*N_wd_min*N_wd_min)
sigma_std = np.sqrt(sigma_squa)

print(sigma_std)
top_x = 40 # top_x score workers for aggregation

dataset_num_list = N_list

num_inputs = 784
num_outputs = 10
# W = torch.zeros(size=(num_inputs, num_outputs), requires_grad=False, dtype=torch.float32)
W = torch.normal(0, 0.01, size=(num_inputs, num_outputs)).requires_grad_(False)
b = torch.zeros(size=(num_outputs,), requires_grad=False, dtype=torch.float32)
model_cur_file_path = '../worker/model_cur/model.pt'
torch.save({"W": W, "b": b}, model_cur_file_path)

transform = transforms.Compose([
    transforms.ToTensor(),    # to PyTorch tensor
    transforms.Normalize((0.5,), (0.5,))  # normalize to [-1, 1]
])

num_rows = 200  # Number of rows in the matrix.
num_samples = 80  # Number of samples drawn for each row.
population = list(range(100))  # Use the sequence from 0 to 99 as the sampling population.

train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)


def train(trainer_list, backdoor):
    for trainer_id in trainer_list:
        # load the id-th worker's dataset for training process
        worker_folder = os.path.join('../worker/dataset/', f'w{trainer_id:02d}')
        data = np.load(os.path.join(worker_folder, "train_data.npy"), allow_pickle=True)
        features = data.item()["features"]
        labels = data.item()["labels"]

        data_len = features.shape[0]
        if backdoor == True:
            if trainer_id in bad_list:
                bad_idx = random.sample(range(data_len), int(data_len*bad_percent))
                features[bad_idx,:,24:,24:]  = 1
                labels[bad_idx] = 1

        # load the current global model
        model_cur_file_path = '../worker/model_cur/model.pt'
        loaded_data = torch.load(model_cur_file_path)
        W = loaded_data["W"].requires_grad_(True)
        b = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(True)

        lr = 0.005
        varphi = 5e-4 / 2

        features = features.reshape(features.shape[0],784)
        for _ in range(2):
            # training process, smooth hinge loss (no softmax)
            outputs = torch.matmul(features.reshape((-1, W.shape[0])), W) + b
            l = pseudo_huber_loss(outputs, labels, delta=1.0)
            # customized optimizer and objective function
            reg = 0.5 * varphi * (torch.sum(W * W) + torch.sum(b * b))
            (l/features.shape[0] + reg).backward()
            with torch.no_grad():
                W -= lr * W.grad
                b -= lr * b.grad
                W.grad.zero_()
                b.grad.zero_()

        W = W.requires_grad_(False)
        b = b.requires_grad_(False)
        noise = torch.normal(0, sigma_std, size=W.shape)
        W += lr*noise
        b_noise = torch.normal(0, sigma_std, size=b.shape)
        b += lr*b_noise

        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pt")
        torch.save({"W": W, "b": b}, model_update_file_path)

# validators use their own dataset to validate trainers' local models, and record scores for later model aggregation.
def validate(round,worker_list, public_dataset=True):
    if public_dataset:
        # prepare public dataset
        data = np.load(os.path.join('../dataset/', "public_dataset.npy"), allow_pickle=True)
        features = data.item()["features"]
        labels = data.item()["labels"]
        features = features.reshape(features.shape[0], 784)

    validator_list = worker_list[-5:]
    trainer_list = worker_list[:-5]
    for validator_name in validator_list:
        score_json = {}
        score_json["validator"] = f'w{validator_name:02d}'
        score_json["score"] = {}
        if not public_dataset:
            # prepare validator's dataset
            val_folder = os.path.join('../worker/dataset/', f'w{validator_name:02d}')
            data = np.load(os.path.join(val_folder, "train_data.npy"), allow_pickle=True)
            features = data.item()["features"]
            labels = data.item()["labels"]
            features = features.reshape(features.shape[0],784)

        # score in order
        for trainer_name in trainer_list:
            # prepare model of id-th trainer
            update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pt")
            update_data = torch.load(update_file_path)
            W_temp = update_data["W"].requires_grad_(False)
            b_temp = update_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)

            # smooth hinge loss for scoring
            outputs = torch.matmul(features, W_temp) + b_temp
            l = pseudo_huber_loss(outputs, labels, delta=1.0)
            accuracy = (- l / features.shape[0]).item()

            score_json["score"][f'w{trainer_name:02d}'] = accuracy

        val_json_path = f'../worker/model_val/w{validator_name:02d}_score.json'
        with open(val_json_path, "w") as json_file:
            json.dump(score_json, json_file, indent=4)
        # print(f'{validator_name} score done.')

    # calculate the mid score
    all_scores = {}
    for val_score in validator_list:
        score_path = f'../worker/model_val/w{val_score:02d}_score.json'
        with open(score_path, "r") as json_file:
            score_data = json.load(json_file)

        scores = score_data["score"]
        for w_i, score in scores.items():
            if w_i not in all_scores:
                all_scores[w_i] = [score]
            else:
                all_scores[w_i].append(score)

    for w_i, scores_list in all_scores.items():
        all_scores[w_i] = statistics.median(scores_list)

    # Save the results to score_info.json.
    val_round = round
    result_file = f"../worker/model_val/mid_score_{val_round:02d}.json"
    with open(result_file, "w") as json_file:
        json.dump(all_scores, json_file, indent=4)


def aggregate(round,worker_list):
    val_round = round
    data_num = dataset_num_list

    with open(f'../worker/model_val/mid_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)

    score_data = {key: value for key, value in score_data.items() if not math.isnan(value) and value != float('-inf')}

    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys

    loaded_data = torch.load('../worker/model_cur/model.pt')
    W = loaded_data["W"].requires_grad_(False)
    W_old = loaded_data["W"].requires_grad_(False)
    b = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)
    b_old = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)

    index_map = {key: int(key[1:]) for key in agg_list}
    result_list = [data_num[index_map[key]] for key in agg_list]

    agg_idx = 0
    total_num = sum(result_list)
    # print(agg_list)

    for agg_worker in agg_list:
        # if int(agg_worker[1:]) in bad_list:
            # print('***: ',agg_worker)
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pt')
        W_temp = loaded_agg["W"].requires_grad_(False)
        b_temp = loaded_agg.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)
        W = W + result_list[agg_idx]/total_num*(W_temp - W_old)
        b = b + result_list[agg_idx]/total_num*(b_temp - b_old)
        agg_idx += 1
    torch.save({"W": W, "b": b}, '../worker/model_cur/model.pt')


data_root = os.path.expanduser('../dataset')
test_dataset = torchvision.datasets.KMNIST(root=data_root, train=False, download=False, transform=transform)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

c_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False)
print('----- start backdoor attack')
asr, r_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=True)
print(f'c_acc={c_acc:.4},r_acc={r_acc:.4},asr={asr:.4}')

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

import argparse
from fed_common import *
from divide_dataset import N_list

# Create the argument parser.
parser = argparse.ArgumentParser(description="KMNIST Hinge Backdoor Krum")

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

print('krum&','bad_node=',bad_node,',bad_percent=',bad_percent)

epsilon_G = 0.002  # 0.01-0.5
delta_G = 0.001
G = 1
T = 200
K = 80
N_wd_min = 200
sigma_squa = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K*K*N_wd_min*N_wd_min)
sigma_std = np.sqrt(sigma_squa)

top_x = 40

dataset_num_list = N_list

num_inputs = 784
num_outputs = 10
# W = torch.zeros(size=(num_inputs, num_outputs), requires_grad=False, dtype=torch.float32)
W = torch.normal(0, 0.01, size=(num_inputs, num_outputs)).requires_grad_(False)
b = torch.zeros(size=(num_outputs,), requires_grad=False, dtype=torch.float32)
model_cur_file_path = '../worker/model_cur/model.pt'
torch.save({"W": W, "b": b}, model_cur_file_path)

print(sigma_std)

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

def find_x_largest_element(input_list, x):
    sorted_list = sorted(input_list, reverse=True)
    if len(sorted_list) >= x:
        return sorted_list[x-1]
    else:
        print("Error: The list does not have at least 5 elements.")
        return None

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

def validate(round,worker_list):
    all_scores = {}
    # score in order
    for trainer_name in worker_list:
        # prepare model of id-th trainer
        update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pt")
        update_data = torch.load(update_file_path)
        W_temp = update_data["W"].requires_grad_(False)

        other_list = [item for item in worker_list if item != trainer_name]

        dis_list = []
        for other in other_list:
            update_file_path = os.path.join('../worker/model_update/', f"w{other:02d}.pt")
            o_data = torch.load(update_file_path)
            W_other = o_data["W"].requires_grad_(False)
            dis = W_other - W_temp
            dis_list.append(np.linalg.norm(dis))

        dis_list.sort()
        score_temp = sum(dis_list[:80-15-2])
        all_scores[f'w{trainer_name:02d}'] = -score_temp

    # Save the results to dis_score.json.
    val_round = round
    result_file = f"../worker/krum_model_val/dis_score_{val_round:02d}.json"
    with open(result_file, "w") as json_file:
        json.dump(all_scores, json_file, indent=4)

def aggregate(round,worker_list):
    val_round = round
    data_num = dataset_num_list

    with open(f'../worker/krum_model_val/dis_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys
    # average_value = sum(top_x_values) / top_x

    loaded_data = torch.load('../worker/model_cur/model.pt')
    W = loaded_data["W"].requires_grad_(False)
    W_old = loaded_data["W"].requires_grad_(False)
    b = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)
    b_old = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)

    # index_map = {key: int(key[1:]) - 1 for key in agg_list}
    # result_list = [data_num[index_map[key]] for key in agg_list]

    # agg_idx = 0
    for agg_worker in agg_list:
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pt')
        W_temp = loaded_agg["W"].requires_grad_(False)
        b_temp = loaded_agg.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)
        W = W + 1/top_x*(W_temp - W_old)
        b = b + 1/top_x*(b_temp - b_old)
        # agg_idx += 1
    torch.save({"W": W, "b": b}, '../worker/model_cur/model.pt')


data_root = os.path.expanduser('../dataset')
test_dataset = torchvision.datasets.KMNIST(root=data_root, train=False, download=False, transform=transform)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

c_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False)
asr, r_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=True)
print(f'c_acc={c_acc:.4},r_acc={r_acc:.4},asr={asr:.4}')

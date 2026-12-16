import torch
import torchvision
from torchvision import transforms
from torch.utils.data import TensorDataset, DataLoader
import os
import numpy as np
import random
from torch import nn
import json
import argparse
from fed_common import *
from divide_dataset import N_list

# Create the argument parser.
parser = argparse.ArgumentParser(description="KMNIST Hinge Backdoor UDP")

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

print('udp&','bad_node=',bad_node,',bad_percent=',bad_percent)

epsilon_i = 0.002  # 10-30
delta_i = 0.001
q = 0.8
T = 200
lr = 0.005

C = 3
D = 200
sigma_std = 2*lr*C/D*np.sqrt(np.log(1/delta_i)*2*q*T)/epsilon_i
top_x = 80
print(sigma_std)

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
                g = W.grad
                g = g/max(1,np.linalg.norm(g)/C)
                W -= lr * g
                b -= lr * b.grad
                W.grad.zero_()
                b.grad.zero_()

        W = W.requires_grad_(False)
        b = b.requires_grad_(False)
        D = features.shape[0]
        sigma_std = 2*lr*C/D*np.sqrt(np.log(1/delta_i)*2*q*T)/epsilon_i
        noise = torch.normal(0, sigma_std, size=W.shape)
        W += lr*noise
        b_noise = torch.normal(0, sigma_std, size=b.shape)
        b += lr*b_noise

        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pt")
        torch.save({"W": W, "b": b}, model_update_file_path)

def validate(round,worker_list):
    # calculate the mid score
    all_scores = {}
    for i in worker_list:
        all_scores[f'w{i:02d}']=i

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
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys
    average_value = sum(top_x_values) / top_x

    loaded_data = torch.load('../worker/model_cur/model.pt')
    W = loaded_data["W"].requires_grad_(False)
    W_old = loaded_data["W"].requires_grad_(False)
    b = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)
    b_old = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)

    index_map = {key: int(key[1:]) for key in agg_list}
    result_list = [data_num[index_map[key]] for key in agg_list]

    agg_idx = 0
    total_num = sum(result_list)
    for agg_worker in agg_list:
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
asr, r_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=True)
print(f'c_acc={c_acc:.4},r_acc={r_acc:.4},asr={asr:.4}')

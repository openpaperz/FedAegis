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

parser = argparse.ArgumentParser(description="MNIST Hinge DP-BREM Backdoor Attack")

parser.add_argument('bnum', type=int, help='Number of bad nodes')
parser.add_argument('bper', type=int, help='Percentage of attacked data')

args = parser.parse_args()

tar = 1

torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

bad_node = args.bnum
bad_percent = args.bper/100
population = list(range(100))
bad_list = random.sample(population, bad_node)

print('dp-brem&','bad_node=',bad_node,',bad_percent=',bad_percent)

epsilon_G = 0.002
delta_G = 0.001
G = 1
T = 200
K = 80
N_wd_min = 200
sigma_squa = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K*K*N_wd_min*N_wd_min)
sigma_std = np.sqrt(sigma_squa)

print(sigma_std)

top_x = 100
lr = 0.005

client_momentums_W = {}
client_momentums_b = {}
beta = 0.9

dataset_num_list = N_list

num_inputs = 784
num_outputs = 10
W = torch.normal(0, 0.01, size=(num_inputs, num_outputs)).requires_grad_(False)
b = torch.zeros(size=(num_outputs,), requires_grad=False, dtype=torch.float32)
model_cur_file_path = '../worker/model_cur/model.pt'
torch.save({"W": W, "b": b}, model_cur_file_path)

transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.5,), (0.5,))
])

num_rows = 200
num_samples = 80
population = list(range(100))

train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)


def train(trainer_list, backdoor):
    for trainer_id in trainer_list:
        worker_folder = os.path.join('../worker/dataset/', f'w{trainer_id:02d}')
        data = np.load(os.path.join(worker_folder, "train_data.npy"), allow_pickle=True)
        features = data.item()["features"]
        labels = data.item()["labels"]

        data_len = features.shape[0]
        if backdoor == True:
            if trainer_id in bad_list:
                bad_idx = random.sample(range(data_len), int(data_len*bad_percent))
                features[bad_idx,:,24:,24:] = 1
                labels[bad_idx] = 1

        model_cur_file_path = '../worker/model_cur/model.pt'
        loaded_data = torch.load(model_cur_file_path)
        W_global = loaded_data["W"]
        b_global = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32))
        W = W_global.clone().requires_grad_(True)
        b = b_global.clone().requires_grad_(True)

        local_lr = 0.005
        varphi = 5e-4 / 2
        features = features.reshape(features.shape[0],784)
        
        for _ in range(2):
            outputs = torch.matmul(features.reshape((-1, W.shape[0])), W) + b
            l = pseudo_huber_loss(outputs, labels, delta=1.0)
            reg = 0.5 * varphi * (torch.sum(W * W) + torch.sum(b * b))
            (l/features.shape[0] + reg).backward()
            with torch.no_grad():
                W -= local_lr * W.grad
                b -= local_lr * b.grad
                W.grad.zero_()
                b.grad.zero_()
        
        g_W = (W_global - W) / local_lr
        g_b = (b_global - b) / local_lr
        
        if trainer_id not in client_momentums_W:
            client_momentums_W[trainer_id] = torch.zeros_like(g_W)
            client_momentums_b[trainer_id] = torch.zeros_like(g_b)
        client_momentums_W[trainer_id] = (1-beta)*g_W + beta*client_momentums_W[trainer_id]
        client_momentums_b[trainer_id] = (1-beta)*g_b + beta*client_momentums_b[trainer_id]
        
        W = W.requires_grad_(False)
        b = b.requires_grad_(False)

        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pt")
        torch.save({"W": client_momentums_W[trainer_id], "b": client_momentums_b[trainer_id]}, model_update_file_path)

def validate(round,worker_list):
    """Simple validation - just assign worker IDs as scores (like MNIST DP-BREM)"""
    all_scores = {}
    for i in worker_list:
        all_scores[f'w{i:02d}']=i

    val_round = round
    result_file = f"../worker/model_val/mid_score_{val_round:02d}.json"
    with open(result_file, "w") as json_file:
        json.dump(all_scores, json_file, indent=4)


def aggregate(round,worker_list):
    """DP-BREM aggregation: simple average without weighting (like MNIST DP-BREM)"""
    val_round = round

    with open(f'../worker/model_val/mid_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)

    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys
    
    K_actual = len(agg_list)
    sigma_squa_actual = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K_actual*K_actual*N_wd_min*N_wd_min)
    sigma_std_actual = np.sqrt(sigma_squa_actual)

    loaded_data = torch.load('../worker/model_cur/model.pt')
    W = loaded_data["W"].requires_grad_(False)
    b = loaded_data.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)

    momentums_W = []
    momentums_b = []
    for agg_worker in agg_list:
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pt')
        momentum_W_temp = loaded_agg["W"].requires_grad_(False)
        momentum_b_temp = loaded_agg.get("b", torch.zeros(size=(num_outputs,), dtype=torch.float32)).requires_grad_(False)
        momentums_W.append(momentum_W_temp)
        momentums_b.append(momentum_b_temp)
    
    aggregated_momentum_W = torch.stack(momentums_W).mean(dim=0)
    aggregated_momentum_b = torch.stack(momentums_b).mean(dim=0)
    
    noise_W = torch.normal(0, sigma_std_actual, size=aggregated_momentum_W.shape)
    noise_b = torch.normal(0, sigma_std_actual, size=aggregated_momentum_b.shape)
    aggregated_momentum_W = aggregated_momentum_W + noise_W
    aggregated_momentum_b = aggregated_momentum_b + noise_b

    W_new = W - lr * aggregated_momentum_W
    b_new = b - lr * aggregated_momentum_b
    
    torch.save({"W": W_new, "b": b_new}, '../worker/model_cur/model.pt')


data_root = os.path.expanduser('../dataset')
test_dataset = torchvision.datasets.MNIST(root=data_root, train=False, download=False, transform=transform)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

c_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False)
print('----- start backdoor attack')
asr, r_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=True)
print(f'c_acc={c_acc:.4},r_acc={r_acc:.4},asr={asr:.4}')

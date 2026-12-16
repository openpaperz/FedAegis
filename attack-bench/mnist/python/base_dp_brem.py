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
from divide_mnist import N_list

# Create the argument parser.
parser = argparse.ArgumentParser(description="MNIST DP-BREM Federated Learning")

# Add two arguments.
parser.add_argument('bnum', type=int, help='Source value')
parser.add_argument('bper', type=int, help='Target value')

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

print('dp-brem&','bad_node=',bad_node,',bad_percent=',bad_percent)

# DP-BREM parameters (from base_fedavg.py)
epsilon_G = 0.002
delta_G = 0.001
G = 1
T = 200
K = 80  # will be dynamically set to len(agg_list) in aggregate()
N_wd_min = 200
sigma_squa = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K*K*N_wd_min*N_wd_min)
sigma_std = np.sqrt(sigma_squa)

print(sigma_std)

top_x = 100
lr = 0.005

# DP-BREM specific: client momentum state
client_momentums = {}  # key: worker_id, value: momentum_tensor
beta = 0.9  # momentum coefficient

dataset_num_list = N_list

num_inputs = 784
num_outputs = 10
W = torch.zeros(size=(num_inputs, num_outputs), requires_grad=False, dtype=torch.float32)
model_cur_file_path = '../worker/model_cur/model.pt'
torch.save({"W": W}, model_cur_file_path)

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
        W_global = loaded_data["W"]
        W = W_global.clone().requires_grad_(True)

        local_lr = 0.005
        varphi = 5e-4 / 2
        features = features.reshape(features.shape[0],784)
        
        # Compute gradient (not update)
        for _ in range(2):
            # training process
            y_hat = softmax(torch.matmul(features.reshape((-1, W.shape[0])), W))
            l = cross_entropy(y_hat, labels)
            # customized optimizer and objective function
            (l/features.shape[0]+varphi*torch.norm(W, p=2)).backward()
            with torch.no_grad():
                W -= local_lr * W.grad
                W.grad.zero_()
        
        # Get gradient g = -(W_new - W_old) / lr (approximation)
        # Actually, we want the final gradient after local training
        g = (W_global - W) / local_lr  # This is the accumulated gradient direction
        
        # Update client momentum (key DP-BREM mechanism!)
        if trainer_id not in client_momentums:
            client_momentums[trainer_id] = torch.zeros_like(g)
        client_momentums[trainer_id] = (1-beta)*g + beta*client_momentums[trainer_id]
        
        W = W.requires_grad_(False)

        # Save momentum (not W, and no local noise in DP-BREM!)
        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pt")
        torch.save({"momentum": client_momentums[trainer_id]}, model_update_file_path)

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

    with open(f'../worker/model_val/mid_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys
    
    # DP-BREM: compute noise based on actual K (number of aggregated clients)
    K_actual = len(agg_list)
    sigma_squa_actual = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K_actual*K_actual*N_wd_min*N_wd_min)
    sigma_std_actual = np.sqrt(sigma_squa_actual)

    # Load all client momentums
    momentums = []
    for agg_worker in agg_list:
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pt')
        momentum_temp = loaded_agg["momentum"].requires_grad_(False)
        momentums.append(momentum_temp)
    
    # Simple average (no weighting in DP-BREM)
    aggregated_momentum = torch.stack(momentums).mean(dim=0)
    
    # Add DP noise to aggregated momentum (key DP-BREM mechanism!)
    noise = torch.normal(0, sigma_std_actual, size=aggregated_momentum.shape)
    aggregated_momentum = aggregated_momentum + noise

    # Load current global model
    loaded_data = torch.load('../worker/model_cur/model.pt')
    W = loaded_data["W"].requires_grad_(False)
    
    # Update model with momentum: W = W - lr * aggregated_momentum (key DP-BREM mechanism!)
    W_new = W - lr * aggregated_momentum
    
    torch.save({"W": W_new}, '../worker/model_cur/model.pt')


data_root = os.path.expanduser('../dataset')
test_dataset = torchvision.datasets.MNIST(root=data_root, train=False, download=False, transform=transform)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

epoch_loss, epoch_acc = main_loop(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False)
# print(f'epoch_loss={epoch_loss},epoch_acc={epoch_acc}')

# for plot
plot_acc_loss(epoch_loss, epoch_acc)

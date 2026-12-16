import torch
import torchvision
from torchvision import transforms
from torch.utils.data import TensorDataset, DataLoader
import os
import numpy as np
import random
from torch import nn
import json

from fed_common import myp
from utils import train as base_train, evaluate, dataset_num_list, LinearRegression

print('dp-brem&')
torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

# DP-BREM parameters
epsilon_G = 0.01
delta_G = 0.001
G = 1
T = 200
K = 80
N_wd_min = 200
sigma_squa = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K*K*N_wd_min*N_wd_min)
sigma_std = np.sqrt(sigma_squa)

print(sigma_std)

top_x = 80
batch_size = 128

num_inputs = 384
num_outputs = 1

# DP-BREM specific: client momentum state (stores state_dict for each client)
client_momentums = {}
beta = 0.9  # momentum coefficient

lr = 0.005

num_rows = 200
num_samples = 80
population = list(range(100))

train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)

def validate(round, worker_list):
    """Simple validation like fedavg.py - just assign worker IDs as scores"""
    all_scores = {}
    for i in worker_list:
        all_scores[f'w{i:02d}'] = i

    val_round = round
    result_file = f"../worker/model_val/mid_score_{val_round:02d}.json"
    with open(result_file, "w") as json_file:
        json.dump(all_scores, json_file, indent=4)

def train_dp_brem(epoch, trainer_list, sigma_std):
    """DP-BREM training: clients compute gradients, update momentum, upload momentum"""
    criterion = nn.MSELoss()
    local_lr = 0.005
    varphi = 5e-4 / 2
    
    for trainer_id in trainer_list:
        worker_folder = os.path.join('../worker/dataset/', f'w{trainer_id:02d}')
        data = np.load(os.path.join(worker_folder, "train_data.npy"), allow_pickle=True)
        features = data.item()["features"]
        labels = data.item()["labels"]

        model_cur_file_path = '../worker/model_cur/model.pth'
        model = LinearRegression(384, 1)
        optimizer = torch.optim.SGD(model.parameters(), lr=local_lr, weight_decay=varphi)
        model.load_state_dict(torch.load(model_cur_file_path))
        
        # Store initial state_dict for gradient computation
        initial_state = model.state_dict()
        
        model.train()
        for _ in range(10):
            outputs = model(features).squeeze().view(-1)
            labels_ = labels.view(-1)
            loss = criterion(outputs, labels_)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        
        # Compute gradients g = (old - new) / lr
        current_state = model.state_dict()
        
        # Update client momentum (key DP-BREM mechanism!)
        if trainer_id not in client_momentums:
            client_momentums[trainer_id] = {}
            for key in initial_state:
                client_momentums[trainer_id][key] = torch.zeros_like(initial_state[key])
        
        momentum_state = {}
        for key in initial_state:
            g = (initial_state[key] - current_state[key]) / (local_lr)
            client_momentums[trainer_id][key] = (1-beta)*g + beta*client_momentums[trainer_id][key]
            momentum_state[key] = client_momentums[trainer_id][key]
        
        # Save momentum state_dict (not model, and no local noise in DP-BREM!)
        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pth")
        torch.save(momentum_state, model_update_file_path)
    
    print(f"epoch{epoch:03d}.", end='')

def aggregate_dp_brem(round, worker_list, top_x):
    """DP-BREM aggregation: simple average like fedavg.py, with momentum"""
    val_round = round

    with open(f'../worker/model_val/mid_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)

    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys
    
    # DP-BREM: compute noise based on actual K (number of aggregated clients)
    K_actual = len(agg_list)
    sigma_squa_actual = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K_actual*K_actual*N_wd_min*N_wd_min)
    sigma_std_actual = np.sqrt(sigma_squa_actual)

    # Load current global model state
    global_state = torch.load('../worker/model_cur/model.pth')
    
    # Simple average aggregation like fedavg.py (1/top_x weighting)
    first_momentum = torch.load(f'../worker/model_update/{agg_list[0]}.pth')
    aggregated_momentum = {}
    
    for key in first_momentum:
        # Initialize with first momentum
        aggregated_momentum[key] = torch.zeros_like(first_momentum[key])
        
        # Simple average: sum and divide by top_x (like aggregate_ave)
        for agg_worker in agg_list:
            loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pth')
            aggregated_momentum[key] = aggregated_momentum[key] + (1/top_x) * loaded_agg[key]
        
        # Add DP noise to aggregated momentum (key DP-BREM mechanism!)
        noise = torch.normal(0, sigma_std_actual, size=aggregated_momentum[key].shape)
        aggregated_momentum[key] = aggregated_momentum[key] + noise
    
    # Update model with momentum: param = param - lr * aggregated_momentum (key DP-BREM mechanism!)
    new_global_state = {}
    for key in global_state:
        new_global_state[key] = global_state[key] - lr * aggregated_momentum[key]
    
    torch.save(new_global_state, '../worker/model_cur/model.pth')

loaded_tensors = torch.load('../dataset/testct.pt')
X_test = loaded_tensors[0]
y_test = loaded_tensors[1]
test_dataset = TensorDataset(X_test, y_test)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

model = LinearRegression(num_inputs, num_outputs)
torch.save(model.state_dict(), '../worker/model_cur/model.pth')

train_loss, test_loss = [], []
for epoch in range(num_rows):
    trainer_list = train_matrix[epoch]

    train_dp_brem(epoch, trainer_list, sigma_std)
    
    all_features = []
    all_labels = []
    for trainer_id in trainer_list:
        worker_folder = os.path.join('../worker/dataset/', f'w{trainer_id:02d}')
        data = np.load(os.path.join(worker_folder, "train_data.npy"), allow_pickle=True).item()
        features = data["features"]
        labels = data["labels"]
        all_features.append(features)
        all_labels.append(labels)

    all_features = torch.cat(all_features, dim=0)
    all_labels = torch.cat(all_labels, dim=0)

    train_dataset = TensorDataset(all_features, all_labels)
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    total_num = len(train_loader.dataset)

    validate(epoch, trainer_list)

    aggregate_dp_brem(epoch, trainer_list, top_x)
    
    ll = evaluate(train_loader, True)
    aa = evaluate(test_loader, False)

    train_loss.append(ll)
    test_loss.append(aa)

# for plot
myp('dp-brem train l', train_loss)
myp('dp-brem test l', test_loss)

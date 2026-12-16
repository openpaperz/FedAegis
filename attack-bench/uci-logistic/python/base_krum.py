import os
import torch
import numpy as np
import random
import json
import argparse
from torch.utils.data import DataLoader, TensorDataset
from torch import nn, optim
from fed_common import *
from divide_dataset import N_list

# Setup Argument Parser
parser = argparse.ArgumentParser(description="UCI SVM Krum")
parser.add_argument("bnum", type=int, help="Number of bad nodes")
parser.add_argument("bper", type=int, help="Percentage of bad samples (0-100)")
args = parser.parse_args()

# Seeding for reproducibility
torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

# Attack Parameters
bad_node = args.bnum
bad_percent = args.bper / 100
population = list(range(100))
bad_list = random.sample(population, bad_node)

print(f"krum& bad_node={bad_node}, bad_percent={bad_percent}")

# Differential Privacy (DP) Parameters
epsilon_G = 0.002
delta_G = 0.001
G = 1
T = totalRound
K = 80
N_wd_min = 200
sigma_squa = (
    np.log(1 / delta_G)
    * G
    * G
    * T
    / (epsilon_G * epsilon_G * K * K * N_wd_min * N_wd_min)
)
sigma_std = np.sqrt(sigma_squa)

# Constants
top_x = 40  # Krum specific: select single or few best
batch_size = 128
dataset_num_list = N_list

# Initialize Global Model
model_cur_file_path = "../worker/model_cur/model.pt"
initial_model = nn.Linear(num_features, num_classes)
torch.save(initial_model.state_dict(), model_cur_file_path)

print(sigma_std)

# Training Matrix Setup
num_rows = 200
num_samples = 80
train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)


def train(trainer_list, backdoor):
    """
    Local training round for selected workers.
    Same as FedAvg train logic.
    """
    global_model_path = "../worker/model_cur/model.pt"
    global_state = torch.load(global_model_path, map_location="cpu")
    
    for trainer_id in trainer_list:
        worker_folder = os.path.join("../worker/dataset/", f"w{trainer_id:02d}")
        data = np.load(
            os.path.join(worker_folder, "train_data.npy"), allow_pickle=True
        ).item()
        features = data["features"]
        labels = data["labels"]

        data_len = features.shape[0]
        if backdoor and trainer_id in bad_list:
            bad_idx = random.sample(range(data_len), int(data_len * bad_percent))
            noise = torch.rand_like(features[bad_idx]) * 0.1
            features[bad_idx] = features[bad_idx] + noise
            labels[bad_idx] = 0

        local_model = nn.Linear(num_features, num_classes)
        local_model.load_state_dict(global_state)
        local_model.train()
        
        # Parameters from MNIST reference
        lr = 0.005
        varphi = 5e-4 / 2
        
        local_epochs = 2 
        dataset = TensorDataset(features, labels)
        loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
        
        for _ in range(local_epochs):
            for X_batch, y_batch in loader:
                if X_batch.shape[1] != num_features:
                    X_batch = X_batch.reshape(-1, num_features)
                
                outputs = local_model(X_batch)
                loss = cross_entropy_loss(outputs, y_batch)
                
                all_params = torch.cat([p.view(-1) for p in local_model.parameters()])
                reg = varphi * torch.norm(all_params, p=2)
                
                total_loss = loss + reg
                
                local_model.zero_grad()
                total_loss.backward()
                
                with torch.no_grad():
                    for param in local_model.parameters():
                        if param.grad is not None:
                            param -= lr * param.grad
                            param.grad.zero_()
        
        with torch.no_grad():
            for param in local_model.parameters():
                noise = torch.normal(0, sigma_std, size=param.shape)
                param.add_(lr * noise)
        
        worker_update_path = os.path.join("../worker/model_update/", f"w{trainer_id:02d}.pt")
        torch.save(local_model.state_dict(), worker_update_path)


def validate(round, worker_list):
    """
    Krum Validation: Calculate Euclidean distances between updates.
    Score = -sum(smallest k distances). We want to maximize score (minimize distance sum).
    """
    all_scores = {}
    
    # Pre-load all updates to memory to avoid repeated IO
    updates = {}
    for trainer_name in worker_list:
        path = os.path.join("../worker/model_update/", f"w{trainer_name:02d}.pt")
        updates[trainer_name] = torch.load(path, map_location="cpu")
    
    # Flatten parameters for easier distance calculation
    # Only weight and bias are relevant
    flattened_updates = {}
    for trainer_name, state in updates.items():
        # Concatenate all params into one vector
        vecs = []
        for key in sorted(state.keys()): # Ensure consistent order
            vecs.append(state[key].view(-1))
        flattened_updates[trainer_name] = torch.cat(vecs)
        
    krum_f = 24 # Number of malicious workers assumed? Or typically n - f - 2 logic
    # Original code used: score_temp = sum(dis_list[: 80 - 15 - 2])
    # 80 participants, select neighbors.
    
    for trainer_name in worker_list:
        current_vec = flattened_updates[trainer_name]
        dis_list = []
        
        for other_name in worker_list:
            if trainer_name == other_name:
                continue
            other_vec = flattened_updates[other_name]
            dist = torch.norm(current_vec - other_vec).item()
            dis_list.append(dist)
            
        dis_list.sort()
        # Sum of closest neighbors
        # Matches original logic: sum(dis_list[: 80 - 15 - 2])
        # This seems to assume ~15 attackers + 2 margin
        score_temp = sum(dis_list[: 80 - 15 - 2])
        all_scores[f"w{trainer_name:02d}"] = -score_temp

    val_round = round
    # Ensure directory exists
    os.makedirs("../worker/krum_model_val", exist_ok=True)
    result_file = f"../worker/krum_model_val/dis_score_{val_round:02d}.json"
    with open(result_file, "w") as json_file:
        json.dump(all_scores, json_file, indent=4)


def aggregate(round, worker_list):
    """
    Krum Aggregation: Select the single best update (or top k) based on score.
    Original code selected top_x=40 and averaged them (Multi-Krum).
    """
    val_round = round
    
    with open(f"../worker/krum_model_val/dis_score_{val_round:02d}.json", "r") as json_file:
        score_data = json.load(json_file)
    
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    selected_workers = [item[0] for item in sorted_score[:top_x]]
    
    if not selected_workers:
        return

    # Initialize accumulator
    first_worker = selected_workers[0]
    first_path = os.path.join("../worker/model_update/", f"{first_worker}.pt")
    agg_state = torch.load(first_path, map_location="cpu")
    
    for key in agg_state:
        agg_state[key] = agg_state[key].float()

    # Sum up
    for worker in selected_workers[1:]:
        path = os.path.join("../worker/model_update/", f"{worker}.pt")
        state = torch.load(path, map_location="cpu")
        for key in agg_state:
            agg_state[key] += state[key]
            
    # Average
    num_selected = len(selected_workers)
    for key in agg_state:
        agg_state[key] /= num_selected
        
    torch.save(agg_state, "../worker/model_cur/model.pt")


# --- Main Execution ---

test_data = np.load("../dataset/test_dataset.npy", allow_pickle=True).item()
test_features = test_data["features"]
test_labels = test_data["labels"]
test_dataset = TensorDataset(test_features, test_labels)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False)

epoch_loss, epoch_acc = main_loop(
    num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False
)

print(f"final_epoch_acc={epoch_acc[-1]}")
plot_acc_loss(epoch_loss, epoch_acc)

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
parser = argparse.ArgumentParser(description="UCI SVM UDP")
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

print(f"udp& bad_node={bad_node}, bad_percent={bad_percent}")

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
print(f"sigma_std: {sigma_std}")

# Constants
top_x = 100
batch_size = 128
dataset_num_list = N_list

# Initialize Global Model
model_cur_file_path = "../worker/model_cur/model.pt"
initial_model = nn.Linear(num_features, num_classes)
torch.save(initial_model.state_dict(), model_cur_file_path)

# Training Matrix Setup
num_rows = 200
num_samples = 80
train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)


def train(trainer_list, backdoor):
    """
    Local training round.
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
        
        # Add DP noise
        with torch.no_grad():
            for param in local_model.parameters():
                noise = torch.normal(0, sigma_std, size=param.shape)
                param.add_(lr * noise)
        
        worker_update_path = os.path.join("../worker/model_update/", f"w{trainer_id:02d}.pt")
        torch.save(local_model.state_dict(), worker_update_path)


def validate(round, worker_list):
    """
    UDP Validation: Uses public dataset to evaluate workers.
    """
    all_scores = {}
    
    # Load Public Dataset for Validation
    public_path = "../dataset/public_dataset.npy"
    if not os.path.exists(public_path):
        print("Public dataset not found for UDP validation!")
        # Fallback to ID-based scoring if no public data
        for i in worker_list:
            all_scores[f"w{i:02d}"] = float(i)
    else:
        public_data = np.load(public_path, allow_pickle=True).item()
        # Fix UserWarning: To copy construct from a tensor, use sourceTensor.clone().detach()
        # Check if it's already a tensor or numpy array
        feat_data = public_data["features"]
        if isinstance(feat_data, torch.Tensor):
            pub_X = feat_data.clone().detach().to(dtype=torch.float32)
        else:
            pub_X = torch.tensor(feat_data, dtype=torch.float32)
            
        label_data = public_data["labels"]
        if isinstance(label_data, torch.Tensor):
            pub_y = label_data.clone().detach().to(dtype=torch.long)
        else:
            pub_y = torch.tensor(label_data, dtype=torch.long)
        
        if pub_X.shape[1] != num_features:
             pub_X = pub_X.reshape(-1, num_features)
        
        # Evaluate each worker's update on public dataset
        for trainer_id in worker_list:
            model_path = os.path.join("../worker/model_update/", f"w{trainer_id:02d}.pt")
            try:
                # Use recommended method to create tensor copy
                state_dict = torch.load(model_path, map_location="cpu")
                model = nn.Linear(num_features, num_classes)
                model.load_state_dict(state_dict)
                model.eval()
                
                with torch.no_grad():
                    outputs = model(pub_X)
                    _, predicted = torch.max(outputs, 1)
                    accuracy = (predicted == pub_y).sum().item() / len(pub_y)
                    
                all_scores[f"w{trainer_id:02d}"] = accuracy
            except Exception as e:
                print(f"Error evaluating worker {trainer_id}: {e}")
                all_scores[f"w{trainer_id:02d}"] = 0.0

    val_round = round
    result_file = f"../worker/model_val/mid_score_{val_round:02d}.json"
    with open(result_file, "w") as json_file:
        json.dump(all_scores, json_file, indent=4)


def aggregate(round, worker_list):
    """
    Aggregation step: Average the parameters of selected models (FedAvg).
    """
    val_round = round
    
    with open(f"../worker/model_val/mid_score_{val_round:02d}.json", "r") as json_file:
        score_data = json.load(json_file)
    
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    selected_workers = [item[0] for item in sorted_score[:top_x]]
    
    if not selected_workers:
        return

    first_worker = selected_workers[0]
    first_path = os.path.join("../worker/model_update/", f"{first_worker}.pt")
    agg_state = torch.load(first_path, map_location="cpu")
    
    for key in agg_state:
        agg_state[key] = agg_state[key].float()

    for worker in selected_workers[1:]:
        path = os.path.join("../worker/model_update/", f"{worker}.pt")
        state = torch.load(path, map_location="cpu")
        for key in agg_state:
            agg_state[key] += state[key]
            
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

import os
import torch
import numpy as np
import random
import json
import statistics
import math
import argparse
from torch.utils.data import DataLoader, TensorDataset
from torch import nn
from fed_common import *
from divide_dataset import N_list

parser = argparse.ArgumentParser(description="UCI SVM Backdoor MyAgg")
parser.add_argument("bnum", type=int, help="Number of bad nodes")
parser.add_argument("bper", type=int, help="Percentage of bad samples")
args = parser.parse_args()

torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

bad_node = args.bnum
bad_percent = args.bper / 100
population = list(range(100))
bad_list = random.sample(population, bad_node)
print(f"myagg& bad_node={bad_node}, bad_percent={bad_percent}")

epsilon_G = 0.002
delta_G = 0.001
G = 1
T = totalRound
K = 75
N_wd_min = 200
sigma_squa = (
    np.log(1 / delta_G)
    * G
    * G
    * T
    / (epsilon_G * epsilon_G * K * K * N_wd_min * N_wd_min)
)
sigma_std = np.sqrt(sigma_squa)
print(sigma_std)

top_x = 40

dataset_num_list = N_list

model_cur_file_path = "../worker/model_cur/model.pt"
initial_model = nn.Linear(num_features, num_classes)
torch.save(initial_model.state_dict(), model_cur_file_path)

num_rows = 200
num_samples = 80
population = list(range(100))

train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)

def train(trainer_list, backdoor):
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
            noise = torch.rand_like(features[bad_idx]) * 0.5
            features[bad_idx] = features[bad_idx] + noise
            labels[bad_idx] = 0

        local_model = nn.Linear(num_features, num_classes)
        local_model.load_state_dict(global_state)
        local_model.train()

        lr = 0.005
        varphi = 5e-4 / 2

        local_epochs = 2
        dataset = TensorDataset(features, labels)
        loader = DataLoader(dataset, batch_size=128, shuffle=True)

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

        model_update_file_path = os.path.join(
            "../worker/model_update/", f"w{trainer_id:02d}.pt"
        )
        torch.save(local_model.state_dict(), model_update_file_path)

def validate(round, worker_list, public_dataset=True):
    features = None
    labels = None
    if public_dataset:
        data = np.load(
            os.path.join("../dataset/", "public_dataset.npy"), allow_pickle=True
        ).item()
        features = data["features"]
        labels = data["labels"]

    validator_list = worker_list[-5:]
    trainer_list = worker_list[:-5]
    for validator_name in validator_list:
        score_json = {}
        score_json["validator"] = f"w{validator_name:02d}"
        score_json["score"] = {}
        if not public_dataset:
            val_folder = os.path.join("../worker/dataset/", f"w{validator_name:02d}")
            data = np.load(
                os.path.join(val_folder, "train_data.npy"), allow_pickle=True
            ).item()
            features = data["features"]
            labels = data["labels"]

        if features is None or labels is None:
            continue

        for trainer_name in trainer_list:
            update_file_path = os.path.join(
                "../worker/model_update/", f"w{trainer_name:02d}.pt"
            )
            update_data = torch.load(update_file_path, map_location="cpu")
            model = nn.Linear(num_features, num_classes)
            model.load_state_dict(update_data)
            model.eval()

            with torch.no_grad():
                if features.shape[1] != num_features:
                    features_eval = features.reshape(-1, num_features)
                else:
                    features_eval = features
                outputs = model(features_eval)
                _, predicted = torch.max(outputs, 1)
                accuracy = (predicted == labels).sum().item() / len(labels)

            score_json["score"][f"w{trainer_name:02d}"] = accuracy

        val_json_path = f"../worker/model_val/w{validator_name:02d}_score.json"
        with open(val_json_path, "w") as json_file:
            json.dump(score_json, json_file, indent=4)

    all_scores = {}
    for val_score in validator_list:
        score_path = f"../worker/model_val/w{val_score:02d}_score.json"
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

    val_round = round
    result_file = f"../worker/model_val/mid_score_{val_round:02d}.json"
    with open(result_file, "w") as json_file:
        json.dump(all_scores, json_file, indent=4)

def aggregate(round, worker_list):
    val_round = round
    data_num = dataset_num_list

    with open(f"../worker/model_val/mid_score_{val_round:02d}.json", "r") as json_file:
        score_data = json.load(json_file)

    score_data = {
        key: value
        for key, value in score_data.items()
        if not math.isnan(value) and value != float("-inf")
    }

    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys
    loaded_data = torch.load("../worker/model_cur/model.pt", map_location="cpu")

    index_map = {key: int(key[1:]) for key in agg_list}
    result_list = [data_num[index_map[key]] for key in agg_list]

    agg_idx = 0
    total_num = sum(result_list)

    agg_state = None
    for agg_worker in agg_list:
        loaded_agg = torch.load(
            f"../worker/model_update/{agg_worker}.pt", map_location="cpu"
        )
        if agg_state is None:
            agg_state = {k: v.float().clone() for k, v in loaded_agg.items()}
        else:
            for k in agg_state:
                agg_state[k] += loaded_agg[k]

    if agg_state is not None:
        for k in agg_state:
            agg_state[k] /= len(agg_list)
        torch.save(agg_state, "../worker/model_cur/model.pt")

test_data = np.load("../dataset/test_dataset.npy", allow_pickle=True).item()
test_features = test_data["features"]
test_labels = test_data["labels"]
test_dataset = TensorDataset(test_features, test_labels)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False)

asr, r_acc = main_loop_backdoor(
    num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=True
)
print(f"ASR={asr:.4f}, R-Acc={r_acc:.4f}")

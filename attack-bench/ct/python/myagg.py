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

from fed_common import myp
from utils import train, evaluate, dataset_num_list, LinearRegression, aggregate_ave, aggregate_weight
print('myagg&')
torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

epsilon_G = 0.01  # 0.01-0.5
delta_G = 0.001
G = 1
T = 200
K = 75
N_wd_min = 200
sigma_squa = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K*K*N_wd_min*N_wd_min)
sigma_std = np.sqrt(sigma_squa)

top_x = 24
batch_size = 128

num_inputs = 384
num_outputs = 1

print(sigma_std)


num_rows = 200  # Number of rows in the matrix.
num_samples = 80  # Number of samples drawn for each row.
population = list(range(100))  # Use the sequence from 0 to 99 as the sampling population.

train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)

def validate(round,worker_list, public_dataset=True):
    if public_dataset:
        # prepare public dataset
        data = np.load(os.path.join('../dataset/', "public_dataset.npy"), allow_pickle=True)
        features = data.item()["features"]
        labels = data.item()["labels"]

    validator_list = worker_list[-5:]
    trainer_list = worker_list[:-5]
    criterion = nn.MSELoss(reduction ='sum')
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

        # score in order
        for trainer_name in trainer_list:
            # prepare model of id-th trainer
            update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pth")
            model = LinearRegression(384, 1)
            model.load_state_dict(torch.load(update_file_path))

            with torch.no_grad():
                outputs = model(features).squeeze()
                val_l = criterion(outputs, labels)

            accuracy = - val_l / features.shape[0]

            score_json["score"][f'w{trainer_name:02d}'] = accuracy.item()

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

loaded_tensors = torch.load('../dataset/testct.pt')
X_test = loaded_tensors[0]
y_test = loaded_tensors[1]
test_dataset = TensorDataset(X_test,y_test)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

model = LinearRegression(num_inputs, num_outputs)
torch.save(model.state_dict(), '../worker/model_cur/model.pth')

train_loss, test_loss = [], []
for epoch in range(num_rows):
    trainer_list = train_matrix[epoch]

    train(epoch, trainer_list, sigma_std)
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

    validate(epoch,trainer_list)

    aggregate_weight(epoch, trainer_list, top_x)
    ll = evaluate(train_loader,True)
    aa = evaluate(test_loader,False)

    train_loss.append(ll)
    test_loss.append(aa)

# for plot
myp('my train l', train_loss)
myp('my test l', test_loss)

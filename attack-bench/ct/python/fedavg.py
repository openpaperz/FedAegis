import torch
import torchvision
from torchvision import transforms
from torch.utils.data import TensorDataset, DataLoader
import os
import numpy as np
import random
from torch import nn
import json
import torch.optim as optim
from utils import train, evaluate, dataset_num_list, LinearRegression, aggregate_ave, aggregate_weight
from fed_common import myp
print('fedavg&')

torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

epsilon_G = 0.01  # 0.01-0.5
delta_G = 0.001
G = 1
T = 200
K = 80
N_wd_min = 200
sigma_squa = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K*K*N_wd_min*N_wd_min)
sigma_std = np.sqrt(sigma_squa)

print(sigma_std)

top_x = 80

num_inputs = 384
num_outputs = 1

num_rows = 200  # Number of rows in the matrix.
num_samples = 80  # Number of samples drawn for each row.
population = list(range(100))  # Use the sequence from 0 to 99 as the sampling population.

train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)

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
    train_loader = DataLoader(train_dataset, batch_size=128, shuffle=True, num_workers=0)
    total_num = len(train_loader.dataset)

    validate(epoch, trainer_list)

    aggregate_ave(epoch, trainer_list, top_x)
    ll = evaluate(train_loader,True)
    train_loss.append(ll)
    aa = evaluate(test_loader,False)
    test_loss.append(aa)


myp('avg train l', train_loss)
myp('avg test l', test_loss)
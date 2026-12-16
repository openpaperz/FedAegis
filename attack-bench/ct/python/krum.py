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
print('krum&')
torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

epsilon_G = 0.01  # 0.01-0.5  # Use 0.01 normally, or 0.005 for more noise.
delta_G = 0.001
G = 1
T = 200
K = 80
N_wd_min = 200
sigma_squa = np.log(1/delta_G)*G*G*T / (epsilon_G*epsilon_G*K*K*N_wd_min*N_wd_min)
sigma_std = np.sqrt(sigma_squa)

top_x = 24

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

def validate(round,worker_list):
    all_scores = {}
    # score in order
    for trainer_name in worker_list:
        # prepare model of id-th trainer
        update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pth")
        update_data = torch.load(update_file_path)
        W_temp = update_data['linear.weight']
        b_temp = update_data['linear.bias']

        other_list = [item for item in worker_list if item != trainer_name]

        dis_list = []
        for other in other_list:
            update_file_path = os.path.join('../worker/model_update/', f"w{other:02d}.pth")
            o_data = torch.load(update_file_path)
            W_other = o_data["linear.weight"]
            b_other = o_data["linear.bias"]

            dis_W = W_other - W_temp
            dis_b = b_other - b_temp
            dis = np.sqrt(np.linalg.norm(dis_W)**2+np.linalg.norm(dis_b)**2)
            dis_list.append(dis)

        dis_list.sort()
        score_temp = sum(dis_list[:80-0-2])
        all_scores[f'w{trainer_name:02d}'] = -score_temp

    # Save the results to dis_score.json.
    val_round = round
    result_file = f"../worker/krum_model_val/dis_score_{val_round:02d}.json"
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

    validate(epoch,trainer_list)

    aggregate_ave(epoch, trainer_list, top_x, True)

    ll = evaluate(train_loader,True)
    train_loss.append(ll)
    aa = evaluate(test_loader,False)
    test_loss.append(aa)


myp('krum train l', train_loss)
myp('krum test l', test_loss)
import argparse
import json
import os
import random
import statistics

import numpy as np
import torch
import torch.optim as optim
import torchvision
from torch import nn
from torch.utils.data import TensorDataset, DataLoader
from torchvision import transforms

from divide_cifar10 import N_list
from fed_common import *

# Create the argument parser.
parser = argparse.ArgumentParser(description="A Python program to accept source and target values.")

# Add two arguments.
parser.add_argument('bnum', type=int, help='Source value')
parser.add_argument('bper', type=int, help='Target value')

# Parse command-line arguments.
args = parser.parse_args()

# tar = 1

torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

trainer_num = 20
bad_node_percent = args.bnum / 100
bad_node = int(bad_node_percent * trainer_num)
bad_percent = args.bper / 100
population = list(range(trainer_num))
bad_list = random.sample(population, bad_node)

top_x = int(0.40 * trainer_num)  # top_x score workers for aggregation

print('krum&', 'bad_node=', bad_node, ',bad_percent=', bad_percent)

epsilon_G = 0.002  # 0.01-0.5
delta_G = 0.001
G = 1
T = totalRound
K = int(0.75 * trainer_num)#75  # randomly selected trainers for drawing noise
N_wd_min = 200
sigma_squa = np.log(1 / delta_G) * G * G * T / (epsilon_G * epsilon_G * K * K * N_wd_min * N_wd_min)
sigma_std = np.sqrt(sigma_squa)

lr = 0.005
num_rows = T  # Number of rows in the matrix.
num_samples = int(0.80 * trainer_num)  # Number of samples drawn for each row.

print(sigma_std)

dataset_num_list = N_list

num_inputs = 784
num_outputs = 10
W = torch.zeros(size=(num_inputs, num_outputs), requires_grad=False, dtype=torch.float32)
model_cur_file_path = '../worker/model_cur/model.pt'

transform = transforms.Compose(
    [transforms.ToTensor(),
     transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))])

criterion = nn.CrossEntropyLoss()

train_matrix = []
for _ in range(num_rows):
    row = random.sample(population, num_samples)
    train_matrix.append(row)


def find_x_largest_element(input_list, x):
    sorted_list = sorted(input_list, reverse=True)
    if len(sorted_list) >= x:
        return sorted_list[x - 1]
    else:
        print("Error: The list does not have at least 5 elements.")
        return None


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
                bad_idx = random.sample(range(data_len), int(data_len * bad_percent))  # Select samples for the attack.
                features[bad_idx, :, 28:, 28:] = 1
                labels[bad_idx] = 1

        # load the current global model
        data = TensorDataset(features, labels)
        # load the current global model
        model = CNNCifar().to(device)
        model_cur_file_path = '../worker/model_cur/model.pt'
        model.load_state_dict(torch.load(model_cur_file_path))

        train_loader = DataLoader(data, batch_size=128, shuffle=True)
        optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=0.001)
        model.train()
        for feature, label in train_loader:
            feature, label = feature.to(device), label.to(device)
            optimizer.zero_grad()
            output = model(feature)
            loss = criterion(output, label)
            loss.backward()
            optimizer.step()

        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pt")

        model.add_noise(sigma_std, lr)

        torch.save(model.state_dict(), model_update_file_path)



def validate(round, worker_list):
    krum_num = len(worker_list)-len(worker_list)//3-2

    worker_update_grad = {}
    for trainer_name in worker_list:
        # prepare model of id-th trainer
        update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pt")
        update_data = torch.load(update_file_path)
        worker_update_grad[trainer_name] = update_data

    all_scores = {}
    # score in order
    for trainer_name in worker_list:
        # prepare model of id-th trainer
        # update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pt")
        # update_data = torch.load(update_file_path)
        update_data = worker_update_grad[trainer_name]

        W_temp = torch.zeros(2)
        W_temp = torch.reshape(W_temp, (-1,)).to(device)
        for key in update_data:
            W_temp = torch.cat((W_temp, torch.reshape(update_data[key], (-1,))), -1)

        other_list = [item for item in worker_list if item != trainer_name]

        dis_list = []
        for other in other_list:
            # update_file_path = os.path.join('../worker/model_update/', f"w{other:02d}.pt")
            # o_data = torch.load(update_file_path)
            o_data = worker_update_grad[other]

            W_other = torch.zeros(2)
            W_other = torch.reshape(W_other, (-1,)).to(device)
            for key in o_data:
                W_other = torch.cat((W_other, torch.reshape(o_data[key], (-1,))), -1)
            dis = torch.sub(W_other, W_temp)
            dis = torch.norm(dis).item()
            dis_list.append(dis)

        dis_list.sort()
        score_temp = sum(dis_list[:krum_num])
        all_scores[f'w{trainer_name:02d}'] = -score_temp

    # Save the results to dis_score.json.
    val_round = round
    result_file = f"../worker/krum_model_val/dis_score_{val_round:02d}.json"
    with open(result_file, "w") as json_file:
        json.dump(all_scores, json_file, indent=4)

def aggregate(round, worker_list):
    val_round = round
    data_num = dataset_num_list

    with open(f'../worker/krum_model_val/dis_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys

    param_dict_new = {}
    if os.path.exists('../worker/model_cur/model.pt'):
        param_dict = torch.load('../worker/model_cur/model.pt')
        for param_tensor in param_dict:
            param_dict_new[param_tensor] = torch.zeros(param_dict[param_tensor].shape)
    else:
        loaded_model = CNNCifar().to(device)
        param_dict = loaded_model.state_dict()
        for param_tensor in param_dict:
            param_dict_new[param_tensor] = torch.zeros(param_dict[param_tensor].shape)
    for agg_worker in agg_list:
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pt', map_location=device)
        for key in loaded_agg.keys():
            delta_tensor = torch.sub(loaded_agg[key], param_dict[key])
            param_dict_new[key] = torch.add(param_dict[key], delta_tensor, alpha=1 / top_x)
    torch.save(param_dict_new, '../worker/model_cur/model.pt')


data_root = os.path.expanduser('../dataset')
test_dataset = torchvision.datasets.CIFAR10(root=data_root, train=False, download=False, transform=transform)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

c_acc, asr_clean, r_acc_clean = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False)
asr, r_acc, epoch_loss, epoch_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=True)
print(f'c_acc={c_acc:.4},r_acc_clean={r_acc_clean:.4},asr_clean={asr_clean:.4} | r_acc={r_acc:.4},asr={asr:.4}')
# for plot
plot_acc_loss(epoch_loss, epoch_acc)

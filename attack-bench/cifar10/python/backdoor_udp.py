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
from divide_cifar10 import N_list
import torch.optim as optim
# Create the argument parser.
parser = argparse.ArgumentParser(description="A Python program to accept source and target values.")

# Add two arguments.
parser.add_argument('bnum', type=int, help='Source value')
parser.add_argument('bper', type=int, help='Target value')

# Parse command-line arguments.
args = parser.parse_args()

#tar = 1
torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

trainer_num = 20
bad_node_percent = args.bnum / 100
bad_node = int(bad_node_percent * trainer_num)
bad_percent = args.bper / 100
population = list(range(trainer_num))
bad_list = random.sample(population, bad_node)

top_x = int(0.80 * trainer_num)  # top_x score workers for aggregation

print('udp&','bad_node=',bad_node,',bad_percent=',bad_percent)

epsilon_i = 0.002  # 10-30
delta_i = 0.001
q = 0.8
T = totalRound
lr = 0.005

C = 3
D = 200 # dataset min
sigma_std = 2*lr*C/D*np.sqrt(np.log(1/delta_i)*2*q*T)/epsilon_i

num_rows = T  # Number of rows in the matrix.
num_samples = int(0.80 * trainer_num)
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
                bad_idx = random.sample(range(data_len), int(data_len*bad_percent))# Select samples for the attack.
                features[bad_idx,:,28:,28:]  = 1
                labels[bad_idx] = 1

        # load the current global model
        data = TensorDataset(features,labels)
        # load the current global model
        model = CNNCifar().to(device)
        model_cur_file_path = '../worker/model_cur/model.pt'
        model.load_state_dict(torch.load(model_cur_file_path))

        train_loader = DataLoader(data, batch_size=128, shuffle=True)
        optimizer = optim.AdamW(model.parameters(), lr=lr, weight_decay=0.001)
        model.train()
        for feature,label in train_loader:
            feature,label = feature.to(device), label.to(device)
            optimizer.zero_grad()
            output = model(feature)
            loss = criterion(output, label)
            loss.backward()
            optimizer.step()

        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pt")

        model.add_noise(sigma_std, lr)

        torch.save(model.state_dict(),model_update_file_path)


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
    data_num = dataset_num_list

    with open(f'../worker/model_val/mid_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys
    average_value = sum(top_x_values) / top_x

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

    index_map = {key: int(key[1:]) for key in agg_list}
    result_list = [data_num[index_map[key]] for key in agg_list]

    agg_idx = 0
    total_num = sum(result_list)
    for agg_worker in agg_list:
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pt',map_location=device)
        for key in loaded_agg.keys():
            delta_tensor=torch.sub(loaded_agg[key],param_dict[key])
            param_dict_new[key]=torch.add(param_dict[key],delta_tensor,alpha=result_list[agg_idx]/total_num)
        agg_idx += 1
    torch.save(param_dict_new, '../worker/model_cur/model.pt')


data_root = os.path.expanduser('../dataset')
test_dataset = torchvision.datasets.CIFAR10(root=data_root, train=False, download=False, transform=transform)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

c_acc, asr_clean, r_acc_clean = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False)
# Reset the global model.
asr, r_acc, epoch_loss, epoch_acc = main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=True)
print(f'c_acc={c_acc:.4},r_acc_clean={r_acc_clean:.4},asr_clean={asr_clean:.4} | r_acc={r_acc:.4},asr={asr:.4}')
# for plot
plot_acc_loss(epoch_loss, epoch_acc)

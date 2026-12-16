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
import math
import torch.optim as optim
import argparse
from fed_common import *
from divide_cifar10 import N_list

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

print('myagg&', 'bad_node=', bad_node, ',bad_percent=', bad_percent)

epsilon_G = 0.002  # 0.01-0.5
delta_G = 0.001
G = 1
T = totalRound
K = int(0.75 * trainer_num)  # randomly selected trainers for drawing noise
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



# validators use their own dataset to validate trainers' local models, and record scores for later model aggregation.
def validate(round, worker_list, public_dataset=True):
    if public_dataset:
        # prepare public dataset
        data = np.load(os.path.join('../dataset/', "public_dataset.npy"), allow_pickle=True)
        features = data.item()["features"]
        labels = data.item()["labels"]
        val_data = TensorDataset(features,labels)
        val_loader = DataLoader(val_data,batch_size=128,shuffle=True)
        validator_num = 1
    else:
        validator_num = 5

    validator_list = worker_list[-validator_num:]
    trainer_list = worker_list[:-validator_num]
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
            val_data = TensorDataset(features,labels)
            val_loader = DataLoader(val_data,batch_size=128,shuffle=True)

        # score in order
        for trainer_name in trainer_list:
            correct = 0
            test_loss = 0
            total = 0
            data_size = len(val_loader.dataset)
            # prepare model of id-th trainer
            model = CNNCifar().to(device)
            update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pt")
            model.load_state_dict(torch.load(update_file_path))

            for X_t, y_t in val_loader:
                X_t, y_t = X_t.to(device), y_t.to(device)
                model.eval()
                output = model(X_t)
                # predict = output.argmax(dim=1, keepdim=True)
                _, predicted = torch.max(output, 1)
                # _, predict = torch.max(output.data, 1)
                total += y_t.shape[0]
                # correct += (predict == y_t).sum()
                correct += torch.sum(torch.eq(predicted, y_t)).item()
                accuracy = 100 * correct / total

            score_json["score"][f'w{trainer_name:02d}'] = accuracy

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


def aggregate(round, worker_list):
    val_round = round
    data_num = dataset_num_list

    with open(f'../worker/model_val/mid_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)
    # score_data identifies the active workers in a round.
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys  # Worker names.

    index_map = {key: int(key[1:]) for key in agg_list}
    result_list = [data_num[index_map[key]] for key in agg_list]

    agg_idx = 0
    total_num = sum(result_list)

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
            param_dict_new[key] = torch.add(param_dict[key], delta_tensor, alpha=result_list[agg_idx] / total_num)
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

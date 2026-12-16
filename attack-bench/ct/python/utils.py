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
import torch.nn.init as init
import math

dataset_num_list = [485, 483, 484, 532, 386, 553, 477, 557, 494, 464, 569, 554, 483, 599, 524, 200, 444, 597, 336, 503, 420, 409, 412, 379, 298, 436, 497, 491, 438, 589, 563, 431, 227, 491, 316, 492, 308, 312, 254, 323, 540, 200, 215, 343, 357, 593, 221, 346, 452, 532, 503, 578, 538, 313, 499, 347, 465, 405, 511, 328, 314, 200, 457, 200, 483, 495, 200, 329, 525, 491, 569, 307, 368, 542, 466, 200, 508, 540, 471, 531, 468, 580, 200, 200, 421, 586, 531, 476, 277, 510, 267, 480, 335, 402, 478, 488, 600, 456, 553, 200]

epsilon_i = 0.01  # 10-30
delta_i = 0.001
q = 0.1
T = 200
lr = 0.005

C = 5
D = 200

random.seed(42)

bad_node = 15
population = list(range(100))
bad_list = random.sample(population, bad_node)

class LinearRegression(nn.Module):
    def __init__(self, input_size, output_size):
        super(LinearRegression, self).__init__()
        self.linear = nn.Linear(input_size, output_size)

    def forward(self, x):
        return self.linear(x)

def train(epoch, trainer_list, sigma_std, UDP=False):
    criterion = nn.MSELoss()
    lr = 0.005
    varphi = 5e-4 / 2
    
    for trainer_id in trainer_list:

        # load the id-th worker's dataset for training process
        worker_folder = os.path.join('../worker/dataset/', f'w{trainer_id:02d}')
        data = np.load(os.path.join(worker_folder, "train_data.npy"), allow_pickle=True)
        features = data.item()["features"]
        labels = data.item()["labels"]

        # load the current global model
        model_cur_file_path = '../worker/model_cur/model.pth'
        model = LinearRegression(384, 1)

        optimizer = optim.SGD(model.parameters(), lr=lr, weight_decay=varphi)
        model.load_state_dict(torch.load(model_cur_file_path))
        model.train()

        for _ in range(10):
            outputs = model(features).squeeze().view(-1)
            labels_ = labels.view(-1)
            loss = criterion(outputs, labels_)
            optimizer.zero_grad()
            loss.backward()

            if UDP==True:
                nn.utils.clip_grad_norm_(model.parameters(), C)

            optimizer.step()

        with torch.no_grad():
            for param in model.parameters():
                if UDP == True:
                    sigma_std = 2*lr*C/D*np.sqrt(np.log(1/delta_i)*2*q*T)/epsilon_i
                noise = torch.normal(0, sigma_std, size=param.shape)
                param.add_(noise)

        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pth")
        torch.save(model.state_dict(), model_update_file_path)
    print(f"epoch{epoch:03d}.",end='')

def evaluate(data_loader,is_train):
    criterion = nn.MSELoss(reduction ='sum')

    test_loss = 0
    data_size = len(data_loader.dataset)

    model = LinearRegression(384, 1)
    model.load_state_dict(torch.load('../worker/model_cur/model.pth'))

    with torch.no_grad():
        for X_t,y_t in data_loader:
            outputs = model(X_t).squeeze().view(-1)
            y_t = y_t.view(-1)
            l = criterion(outputs, y_t)
            test_loss += l

    if is_train:
        print(f"train l: {test_loss/data_size:08.4f}--",end='')
        return test_loss.item()/data_size
    else:
        print(f"test l: {test_loss/data_size:08.4f}")
        return test_loss.item()/data_size

def aggregate_ave(round, worker_list, top_x, is_krum = False):
    val_round = round
    data_num = dataset_num_list
    fname = f'../worker/model_val/mid_score_{val_round:02d}.json'
    if is_krum:
        fname = f'../worker/krum_model_val/dis_score_{val_round:02d}.json'
    with open(fname, "r") as json_file:
        score_data = json.load(json_file)
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys

    loaded_data = torch.load('../worker/model_cur/model.pth')
    W = loaded_data['linear.weight']
    b = loaded_data['linear.bias']
    W_old = loaded_data['linear.weight']
    b_old = loaded_data['linear.bias']

    index_map = {key: int(key[1:]) - 1 for key in agg_list}
    result_list = [data_num[index_map[key]] for key in agg_list]

    for agg_worker in agg_list:
        # if int(agg_worker[1:]) in bad_list:
            # print('\n***: ',agg_worker)
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pth')
        W_temp = loaded_agg['linear.weight']
        b_temp = loaded_agg['linear.bias']
        W = W + 1/top_x*(W_temp - W_old)
        b = b + 1/top_x*(b_temp - b_old)
    torch.save({'linear.weight': W, 'linear.bias': b}, '../worker/model_cur/model.pth')

def aggregate_weight(round, worker_list, top_x):
    val_round = round
    data_num = dataset_num_list

    with open(f'../worker/model_val/mid_score_{val_round:02d}.json', "r") as json_file:
        score_data = json.load(json_file)

    score_data = {key: value for key, value in score_data.items() if not math.isnan(value) and value != float('-inf')}
    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys

    loaded_data = torch.load('../worker/model_cur/model.pth')
    W = loaded_data['linear.weight']
    b = loaded_data['linear.bias']
    W_old = loaded_data['linear.weight']
    b_old = loaded_data['linear.bias']

    index_map = {key: int(key[1:]) - 1 for key in agg_list}
    result_list = [data_num[index_map[key]] for key in agg_list]

    agg_idx = 0
    total_num = sum(result_list)
    for agg_worker in agg_list:
        # if int(agg_worker[1:]) in bad_list:
            # print('\n***: ',agg_worker)
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pth')
        W_temp = loaded_agg['linear.weight']
        b_temp = loaded_agg['linear.bias']
        W = W + result_list[agg_idx]/total_num*(W_temp - W_old)
        b = b + result_list[agg_idx]/total_num*(b_temp - b_old)
        agg_idx += 1
    torch.save({'linear.weight': W, 'linear.bias': b}, '../worker/model_cur/model.pth')
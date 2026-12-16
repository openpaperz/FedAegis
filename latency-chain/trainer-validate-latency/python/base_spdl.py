import time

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

import argparse
from fed_common import *


torch.manual_seed(42)
random.seed(42)
np.random.seed(42)

population = list(range(100))

def get_sigma_std(trainer_num):
    epsilon_G = 0.002
    delta_G = 0.001
    G = 1
    T = 200
    K = trainer_num  # randomly selected trainers for drawing noise. 75
    N_wd_min = 200
    sigma_squa = np.log(1 / delta_G) * G * G * T / (epsilon_G * epsilon_G * K * K * N_wd_min * N_wd_min)
    sigma_std = np.sqrt(sigma_squa)

    print(sigma_std)
    return sigma_std


dataset_num_list = [200, 200, 200, 1700, 262, 1695, 200, 200, 294, 1448, 1570, 1427, 1715, 200, 200, 976, 200, 200, 200,
                    200, 1820, 200, 200, 200, 1643, 200, 200, 1764, 486, 1235, 200, 211, 200, 1853, 221, 1500, 200,
                    1899, 200, 200, 200, 200, 200, 410, 1437, 630, 1383, 200, 200, 200, 200, 200, 200, 652, 897, 200,
                    200, 1407, 1299, 225, 200, 200, 200, 200, 200, 200, 200, 200, 1694, 379, 200, 608, 200, 200, 200,
                    1065, 200, 255, 200, 200, 1467, 1353, 200, 200, 667, 747, 1717, 202, 202, 2000, 200, 1531, 200, 200,
                    410, 200, 200, 1851, 793, 200]

num_inputs = 784
num_outputs = 10
W = torch.zeros(size=(num_inputs, num_outputs), requires_grad=False, dtype=torch.float32)
model_cur_file_path = '../worker/model_cur/model.pt'
# torch.save({"W": W}, model_cur_file_path)

transform = transforms.Compose([
    transforms.ToTensor(),  # to PyTorch tensor
    transforms.Normalize((0.5,), (0.5,))  # normalize to [-1, 1]
])


# validators use their own dataset to validate trainers' local models, and record scores for later model aggregation.
def validate_by_one_validator(epoch, trainer_list):
    krum_num = len(trainer_list)-len(trainer_list)//3-2

    worker_update_grad = {}
    for trainer_name in trainer_list:
        # prepare model of id-th trainer
        update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pt")
        update_data = torch.load(update_file_path)
        worker_update_grad[trainer_name] = update_data

    all_scores = {}

    # score in order
    for trainer_name in trainer_list:
        # prepare model of id-th trainer
        # update_file_path = os.path.join('../worker/model_update/', f"w{trainer_name:02d}.pt")
        # update_data = torch.load(update_file_path)
        update_data = worker_update_grad[trainer_name]
        W_temp = update_data["W"].requires_grad_(False)

        other_list = [item for item in trainer_list if item != trainer_name]

        # calculate multi-krum model score.
        dis_list = []
        for other in other_list:
            # update_file_path = os.path.join('../worker/model_update/', f"w{other:02d}.pt")
            # o_data = torch.load(update_file_path)
            o_data = worker_update_grad[other]
            W_other = o_data["W"].requires_grad_(False)
            dis = W_other - W_temp
            dis_list.append(np.linalg.norm(dis))

        dis_list.sort()
        score_temp = sum(dis_list[:krum_num])
        all_scores[f'w{trainer_name:02d}'] = -score_temp # since the score will be sorted in descending order in aggregate(), minus sign is put in the distance value.

    return all_scores


def aggregate(epoch, worker_list, score_data, current_model, top_x):
    data_num = dataset_num_list

    # with open(f'../worker/model_val/mid_score_{val_round:02d}.json', "r") as json_file:
    #     score_data = json.load(json_file)
    #
    # score_data = {key: value for key, value in score_data.items() if not math.isnan(value) and value != float('-inf')}

    sorted_score = sorted(score_data.items(), key=lambda x: x[1], reverse=True)
    # top_x_values = [item[1] for item in sorted_score[:top_x]]
    sorted_keys = [item[0] for item in sorted_score[:top_x]]

    agg_list = sorted_keys # get top score models for aggregation

    # loaded_data = torch.load('../worker/model_cur/model.pt')
    W = current_model["W"].requires_grad_(False)
    W_old = current_model["W"].requires_grad_(False)

    for agg_worker in agg_list:
        # if int(agg_worker[1:]) in bad_list:
        # print('***: ',agg_worker)
        loaded_agg = torch.load(f'../worker/model_update/{agg_worker}.pt')
        W_temp = loaded_agg["W"].requires_grad_(False)
        W = W + 1/top_x*(W_temp - W_old)


data_root = os.path.expanduser('../dataset')
test_dataset = torchvision.datasets.MNIST(root=data_root, train=False, download=False, transform=transform)
test_loader = DataLoader(test_dataset, batch_size=128, shuffle=False, num_workers=0)

def local_validate(trainer_list):
    current_model = torch.load('../worker/model_cur/model.pt')

    top_x = len(trainer_list) * 40 // 100  # top_x score workers for aggregation

    # (trainer_local_model_validate_time * trainer_num) + aggregate_time
    # validate() time = trainer_local_model_validate_time * trainer_num

    start_time = time.time()
    all_scores = validate_by_one_validator(0, trainer_list)
    end_time = time.time()
    validate_time = (end_time - start_time)

    start_time = time.time()
    aggregate(0, trainer_list, all_scores, current_model, top_x)
    end_time = time.time()
    aggregate_time = end_time - start_time

    return validate_time, aggregate_time


if __name__ == '__main__':
    times = 1000
    trainer_nums = [x+10 for x in range(0, 100, 10)]
    results = []

    for trainer_num in trainer_nums:
        sum_time = 0
        for i in range(times):
            trainers = random.sample(population, trainer_num)
            val_time, agg_time = local_validate(trainers)
            sum_time += val_time + agg_time

        print(f'average local validation time: {sum_time / times}(s) [{trainer_num}]')
        results.append(sum_time / times)

    print(results)
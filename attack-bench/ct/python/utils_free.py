"""Noise-free version of utils: train() without DP noise."""
import torch
import os
import numpy as np
from utils import LinearRegression

def train(epoch, trainer_list):
    criterion = torch.nn.MSELoss()
    lr = 0.005
    varphi = 5e-4 / 2

    for trainer_id in trainer_list:
        worker_folder = os.path.join('../worker/dataset/', f'w{trainer_id:02d}')
        data = np.load(os.path.join(worker_folder, "train_data.npy"), allow_pickle=True)
        features = data.item()["features"]
        labels = data.item()["labels"]

        model_cur_file_path = '../worker/model_cur/model.pth'
        model = LinearRegression(384, 1)
        optimizer = torch.optim.SGD(model.parameters(), lr=lr, weight_decay=varphi)
        model.load_state_dict(torch.load(model_cur_file_path))
        model.train()

        for _ in range(10):
            outputs = model(features).squeeze().view(-1)
            labels_ = labels.view(-1)
            loss = criterion(outputs, labels_)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        # no noise added (noise-free baseline)

        model_update_file_path = os.path.join('../worker/model_update/', f"w{trainer_id:02d}.pth")
        torch.save(model.state_dict(), model_update_file_path)
    print(f"epoch{epoch:03d}.", end='')

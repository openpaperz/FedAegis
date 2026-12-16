import os
import pandas as pd
from sklearn.model_selection import train_test_split
import torch
from torch.utils.data import TensorDataset, random_split
import numpy as np

torch.manual_seed(42)
np.random.seed(42)

# Read the CSV file.
data = pd.read_csv('../dataset/ct.csv')

# Assume the CSV features run from the second column to the second-to-last column.
features = data.iloc[:, 1:-1].values

# Assume the prediction targets are in the last CSV column.
target = data.iloc[:, -1].values

# Convert to PyTorch tensors.
X = torch.tensor(features, dtype=torch.float32)
y = torch.tensor(target, dtype=torch.float32)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

torch.save((X_test, y_test), '../dataset/testct.pt')

# loaded_tensors = torch.load(file_path)
# # Retrieve the loaded tensors separately.
# loaded_tensor1 = loaded_tensors[0]
# loaded_tensor2 = loaded_tensors[1]

# Split the dataset into 100 partitions; N_list gives the sample count for each partition.
N_list = [485, 483, 484, 532, 386, 553, 477, 557, 494, 464, 569, 554, 483, 599, 524, 200, 444, 597, 336, 503, 420, 409, 412, 379, 298, 436, 497, 491, 438, 589, 563, 431, 227, 491, 316, 492, 308, 312, 254, 323, 540, 200, 215, 343, 357, 593, 221, 346, 452, 532, 503, 578, 538, 313, 499, 347, 465, 405, 511, 328, 314, 200, 457, 200, 483, 495, 200, 329, 525, 491, 569, 307, 368, 542, 466, 200, 508, 540, 471, 531, 468, 580, 200, 200, 421, 586, 531, 476, 277, 510, 267, 480, 335, 402, 478, 488, 600, 456, 553, 200]

train_dataset = TensorDataset(X_train, y_train)
data_splits = torch.utils.data.random_split(train_dataset, N_list)

output_folder = "../worker/dataset/"

for i, data_split in enumerate(data_splits):
    # Create a directory to save sample partition i.
    worker_folder = os.path.join(output_folder, f"w{i :02d}")
    os.makedirs(worker_folder, exist_ok=True)

    # Save the sample data as NumPy files.
    features = torch.stack([sample[0] for sample in data_split])
    labels = torch.tensor([sample[1] for sample in data_split])

    np.save(os.path.join(worker_folder, "train_data.npy"), {"features": features, "labels": labels})
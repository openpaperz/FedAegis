import os
import numpy as np
import pandas as pd
import torch

torch.manual_seed(42)
# random.seed(42)
np.random.seed(42)

sample_size = 2000
# Read the CSV file.
df = pd.read_csv('../dataset/ct.csv')
data = df.sample(n=sample_size) if len(df) > sample_size else df

# Assume the CSV features run from the second column to the second-to-last column.
features = data.iloc[:, 1:-1].values

# Assume the prediction targets are in the last CSV column.
target = data.iloc[:, -1].values

# Convert to PyTorch tensors.
features = torch.tensor(features, dtype=torch.float32)
labels = torch.tensor(target, dtype=torch.float32)

# Set the dataset root directory.
output_folder = "../dataset"

np.save(os.path.join(output_folder, "public_dataset.npy"), {"features": features, "labels": labels})

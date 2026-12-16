import os
import torch
import numpy as np
import torchvision
from torchvision import transforms

torch.manual_seed(42)
# random.seed(42)
np.random.seed(42)


# Set the dataset root directory.
data_root = "../dataset/"

# Define the data preprocessing transforms.
transform = transforms.Compose([
    transforms.ToTensor(),    # Convert the image to a PyTorch tensor.
    transforms.Normalize((0.5,), (0.5,))  # Normalize pixel values to [-1, 1].
])

# Load the MNIST training set.
train_dataset = torchvision.datasets.FashionMNIST(root=data_root, train=True, download=True, transform=transform)

# sample public dataset
sample_size = 2000
# Generate sample_size random indices.
indices = torch.randperm(len(train_dataset))[:sample_size]
# Create the sampler.
sampler = torch.utils.data.SubsetRandomSampler(indices)
# Create the data loader using the sampler.
random_data_loader = torch.utils.data.DataLoader(train_dataset, batch_size=sample_size, sampler=sampler)
# Retrieve the randomly sampled data.
random_samples = next(iter(random_data_loader))

output_folder = "../dataset"
# Save the sample data as NumPy files.
features = random_samples[0]
labels = random_samples[1]

np.save(os.path.join(output_folder, "public_dataset.npy"), {"features": features, "labels": labels})

# Get the indices of the remaining data.
all_indices = set(range(len(train_dataset)))
remaining_indices = sorted(list(all_indices - set(indices.tolist())))

# Create a subset of the remaining data.
train_dataset = torch.utils.data.Subset(train_dataset, remaining_indices)


# ====

# Split the data remaining after removing sample_size samples into 100 partitions; N_list gives the sample count for each partition.
# N_list = [200, 200, 200, 1700, 262, 1695, 200, 200, 294, 1448, 1570, 1427, 1715, 200, 200, 976, 200, 200, 200, 200, 1820, 200, 200, 200, 1643, 200, 200, 1764, 486, 1235, 200, 211, 200, 1853, 221, 1500, 200, 1899, 200, 200, 200, 200, 200, 410, 1437, 630, 1383, 200, 200, 200, 200, 200, 200, 652, 897, 200, 200, 1407, 1299, 225, 200, 200, 200, 200, 200, 200, 200, 200, 1694, 379, 200, 608, 200, 200, 200, 1065, 200, 255, 200, 200, 1467, 1353, 200, 200, 667, 747, 1717, 202, 202, 2000, 200, 1531, 200, 200, 410, 200, 200, 1851, 793, 200]
N_list = [200, 200, 200, 1500, 262, 1495, 200, 200, 294, 1348, 1570, 1427, 1715, 200, 200, 876, 200, 200, 200, 200, 1820, 200, 200, 200, 1343, 200, 200, 1764, 386, 1235, 200, 211, 200, 1853, 221, 1500, 200, 1899, 200, 200, 200, 200, 200, 410, 1437, 530, 1383, 200, 200, 200, 200, 200, 200, 652, 797, 200, 200, 1407, 999, 225, 200, 200, 200, 200, 200, 200, 200, 200, 1694, 379, 200, 608, 200, 200, 200, 865, 200, 255, 200, 200, 1367, 1153, 200, 200, 667, 747, 1717, 202, 202, 2000, 200, 1531, 200, 200, 410, 200, 200, 1851, 793, 200]
data_splits = torch.utils.data.random_split(train_dataset, N_list)

output_folder = "../worker/dataset/"

for i, data_split in enumerate(data_splits):
    # Create a directory to save sample partition i.
    worker_folder = os.path.join(output_folder, f"w{i :02d}")
    # Check whether the directory exists and delete it if it does.
    if os.path.exists(worker_folder):
        import shutil
        shutil.rmtree(worker_folder)
    # Create a new directory.
    os.makedirs(worker_folder)

    # Save the sample data as NumPy files.
    features = torch.stack([sample[0] for sample in data_split])
    labels = torch.tensor([sample[1] for sample in data_split])

    np.save(os.path.join(worker_folder, "train_data.npy"), {"features": features, "labels": labels})
import os
import torch
import numpy as np
import torchvision
from torchvision import transforms

torch.manual_seed(42)
np.random.seed(42)

# Set the dataset root directory.
data_root = "../dataset/"

# Define preprocessing transforms for CIFAR-10 images, which have 3 RGB channels.
transform = transforms.Compose([
    transforms.ToTensor(),    # Convert the image to a PyTorch tensor.
    transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))  # Normalize pixel values to [-1, 1].
])

# Load the CIFAR-10 training set.
train_dataset = torchvision.datasets.CIFAR10(root=data_root, train=True, download=True, transform=transform)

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
os.makedirs(output_folder, exist_ok=True)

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
# CIFAR-10: 50000 training samples - 2000 public samples = 48000 worker samples.
# 100 workers, with a minimum of 200 samples per worker for DP noise calculation.
# Scale the sample counts proportionally, following the MNIST N_list pattern.
# Total: 48000, Min: 200, Max: 1606
N_list = [200, 200, 200, 1275, 251, 1271, 200, 200, 277, 1150, 1333, 1215, 1653, 200, 200, 759, 200, 200, 200, 200, 1140, 200, 200, 200, 1145, 200, 200, 1286, 353, 1056, 200, 209, 200, 1168, 217, 1275, 200, 1206, 200, 200, 200, 200, 200, 373, 1223, 473, 1179, 200, 200, 200, 200, 200, 200, 574, 694, 200, 200, 1198, 861, 220, 200, 200, 200, 200, 200, 200, 200, 200, 1644, 348, 200, 537, 200, 200, 200, 750, 200, 245, 200, 200, 1165, 988, 200, 200, 586, 652, 1047, 201, 201, 200, 200, 1301, 200, 200, 373, 200, 200, 1038, 690, 200]

data_splits = torch.utils.data.random_split(train_dataset, N_list)

output_folder = "../worker/dataset/"

for i, data_split in enumerate(data_splits):
    # Create a directory to save sample partition i.
    worker_folder = os.path.join(output_folder, f"w{i:02d}")
    os.makedirs(worker_folder, exist_ok=True)

    # Save the sample data as NumPy files.
    features = torch.stack([sample[0] for sample in data_split])
    labels = torch.tensor([sample[1] for sample in data_split])

    np.save(os.path.join(worker_folder, "train_data.npy"), {"features": features, "labels": labels})

print("CIFAR-10 dataset division completed!")
print(f"Public dataset: 2000 samples")
print(f"Worker datasets: {len(N_list)} workers, {sum(N_list)} total samples")
print(f"Min worker samples: {min(N_list)}, Max worker samples: {max(N_list)}")

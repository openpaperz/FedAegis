import os
import torch
import numpy as np
import torchvision
from torch.utils.data import ConcatDataset
from torchvision import transforms

torch.manual_seed(42)
# random.seed(42)
np.random.seed(42)

sample_size = 2000
# Set the dataset root directory.
data_root = "../dataset/"

# Define the data preprocessing transforms.
transform = transforms.Compose([
    transforms.ToTensor(),    # Convert the image to a PyTorch tensor.
    transforms.Normalize((0.5,), (0.5,))  # Normalize pixel values to [-1, 1].
])

# Load the MNIST training set.
train_dataset = torchvision.datasets.MNIST(root=data_root, train=True, download=False, transform=transform)
test_dataset = torchvision.datasets.MNIST(root=data_root, train=False, download=False, transform=transform)

# Combine the training and test sets.
combined_dataset = ConcatDataset([train_dataset, test_dataset])


# Generate 100 random indices.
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

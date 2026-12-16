import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
from torch.utils.data import TensorDataset, DataLoader
from torchvision import datasets, transforms
from torchvision.transforms import ToTensor
from divide_cifar10 import CNNCifar
import os
import numpy as np
# Select the device (GPU or CPU).
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Define data preprocessing.
transform = transforms.Compose([
    transforms.ToTensor(),  # Convert the image to a tensor.
    transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))  # Normalize.
])

# Load the CIFAR-10 dataset.
train_dataset = datasets.CIFAR10(root='../dataset', train=True, download=True, transform=transform)
test_dataset = datasets.CIFAR10(root='../dataset', train=False, download=True, transform=transform)

# Create the data loader.

test_loader = DataLoader(test_dataset, batch_size=64, shuffle=False)

# Define the CNN model.
class CNN(nn.Module):
    def __init__(self):
        super(CNN, self).__init__()
        self.conv1 = nn.Conv2d(3, 32, kernel_size=3, padding=1)
        self.conv2 = nn.Conv2d(32, 64, kernel_size=3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.fc1 = nn.Linear(64 * 8 * 8, 512)
        self.fc2 = nn.Linear(512, 10)

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))  # Convolutional layer 1 + pooling.
        x = self.pool(F.relu(self.conv2(x)))  # Convolutional layer 2 + pooling.
        x = x.view(-1, 64 * 8 * 8)  # Flatten.
        x = F.relu(self.fc1(x))  # Fully connected layer 1.
        x = self.fc2(x)  # Fully connected layer 2.
        return x

# Initialize the model, loss function, and optimizer.
model = CNNCifar().to(device)
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

trainer_id = 1
worker_folder = os.path.join('../worker/dataset/', f'w{trainer_id:02d}')
data = np.load(os.path.join(worker_folder, "train_data.npy"), allow_pickle=True)
features = data.item()["features"]
labels = data.item()["labels"]
data = TensorDataset(features,labels)
train_loader = DataLoader(data, batch_size=64, shuffle=True)
# Training function.
def train(epoch):
    model.train()
    running_loss = 0.0
    for batch_idx, (data, target) in enumerate(train_loader):
        data, target = data.to(device), target.to(device)
        optimizer.zero_grad()
        output = model(data)
        loss = criterion(output, target)
        loss.backward()
        optimizer.step()
        running_loss += loss.item()
        if batch_idx % 100 == 99:  # Print the loss every 100 batches.
            print(f"Epoch {epoch + 1}, Batch {batch_idx + 1}, Loss: {running_loss / 100:.4f}")
            running_loss = 0.0

# Test function.
def test():
    model.eval()
    test_loss = 0
    correct = 0
    with torch.no_grad():
        for data, target in test_loader:
            data, target = data.to(device), target.to(device)
            output = model(data)
            test_loss += criterion(output, target).item()
            pred = output.argmax(dim=1, keepdim=True)
            correct += pred.eq(target.view_as(pred)).sum().item()
    test_loss /= len(test_loader.dataset)
    accuracy = 100. * correct / len(test_loader.dataset)
    print(f"Test Loss: {test_loss:.4f}, Accuracy: {accuracy:.2f}%")

# Train and test.
for epoch in range(100):  # Train for 10 epochs.
    train(epoch)
    test()

# Save the model.
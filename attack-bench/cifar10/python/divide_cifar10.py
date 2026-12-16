import os
import torch
import numpy as np
import torchvision
from torchvision import transforms

torch.manual_seed(42)
# random.seed(42)
np.random.seed(42)

'''
import random
new_list=[]
def random_num_with_fix_total(maxValue, num):

    a = random.sample(range(1,maxValue), k=num-1) # Sample 20 values from 1~99.
    a.append(0)   # Add the starting boundary.
    a.append(maxValue)
    a = sorted(a)
    b = [ a[i]-a[i-1]+200 for i in range(1, len(a)) ] # Use a list comprehension to calculate gaps between consecutive values.
    new_list.append(b)
    print(b)
    print(len(b))
    print( sum(b))

random_num_with_fix_total(30000, 100)
print(new_list)
'''

# Split the dataset into 100 partitions; N_list gives the sample count for each partition.
'''
N_list =[489, 299, 323, 337, 248, 748, 702, 417, 556, 200, 452, 853, 377, 615, 301, 278, 439, 1494, 515, 279, 387, 401, 294, 346, 361, 209, 216, 399, 472, 860, 333, 279, 492, 787, 269, 424, 558, 345, 735, 582, 227, 394, 316, 646, 314, 798, 204, 254, 448, 363, 208, 216, 575, 202, 213, 662, 234, 463, 575, 363, 393, 440, 373, 243, 1046, 409, 332, 1486, 478, 487, 531, 1004, 1092, 219, 510, 392, 629, 317, 456, 397, 295, 814, 705, 239, 1313, 525, 797, 287, 437, 254, 1050, 312, 512, 399, 920, 616, 217, 329, 858, 1541]
result = []
# Iterate over N_list in steps of 5.
for i in range(0, len(N_list), 5):
    # Sum each group of 5 elements.
    group_sum = sum(N_list[i:i + 5])
    result.append(group_sum)
N_list = result
'''
# Exclude sample_size=2000 samples. Range: 200 - 4000.
N_list = [1696, 2623, 2598, 3005, 1789, 200, 2160, 2644, 1897, 2067, 4000, 1902, 2495, 3192, 3356, 2103, 3366, 2300, 3193, 1414]

if __name__ == "__main__":
    print("divide_cifar10")
    # Set the dataset root directory.
    data_root = "../dataset/"

    # Define the data preprocessing transforms.
    '''
    transform = transforms.Compose([
        transforms.ToTensor(),    # Convert the image to a PyTorch tensor.
        transforms.Normalize((0.5,), (0.5,))  # Normalize pixel values to [-1, 1].
    ])
    '''

    transform = transforms.Compose(
        [transforms.ToTensor(),
         transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))])
    # Load the training set.
    train_dataset = torchvision.datasets.CIFAR10(root=data_root, train=True, download=True, transform=transform)

    # sample public dataset
    sample_size = 2000
    def sample_r(sample_size):
        # Generate sample_size random indices.
        indices = torch.randperm(len(train_dataset))[:sample_size]
        # Create the sampler.
        sampler = torch.utils.data.SubsetRandomSampler(indices)
        # Create the data loader using the sampler.
        random_data_loader = torch.utils.data.DataLoader(train_dataset, batch_size=sample_size, sampler=sampler)
        # Retrieve the randomly sampled data.
        return indices, next(iter(random_data_loader))

    indices, random_samples = sample_r(sample_size)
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
    #===


    # N_list3 = np.array(N_list)*5/6
    # N_list3 = N_list3.astype(int)
    # N_list3[-1]+=50000-sum(N_list3)


    output_folder = "../worker/dataset/"
    data_splits = torch.utils.data.random_split(train_dataset, N_list)
    for i, data_split in enumerate(data_splits):

        # for i, v in enumerate(N_list):
        #     _, random_samples = sample_r(v)
        # Create a directory to save sample partition i.

        worker_folder = os.path.join(output_folder, f"w{i :02d}")
        if(os.path.exists(worker_folder)==False):
            os.makedirs(worker_folder)
        # Save the sample data as NumPy files.
        # features = random_samples[0]
        # labels = random_samples[1]
        features = torch.stack([sample[0] for sample in data_split])
        labels = torch.tensor([sample[1] for sample in data_split])

        np.save(os.path.join(worker_folder, "train_data.npy"), {"features": features, "labels": labels})

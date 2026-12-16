import os
import torch
import numpy as np
import pandas as pd

torch.manual_seed(42)
np.random.seed(42)

# N_list adjusted for Sensorless Drive Diagnosis (~44,800 worker train samples)
# Public: 2000 from train, Workers: 44808, Test: 11701
# Note: Min worker size is 200 for DP noise calculation (N_wd_min)
N_list = [200, 205, 205, 1047, 242, 1043, 205, 205, 263, 947, 1091, 999, 1185, 205, 205, 641, 205, 205, 205, 205, 1255, 205, 205, 205, 943, 205, 205, 1218, 322, 875, 205, 209, 205, 1278, 216, 1047, 205, 1283, 205, 205, 205, 205, 205, 339, 1007, 417, 973, 205, 205, 205, 205, 205, 205, 496, 592, 205, 205, 989, 722, 219, 205, 205, 205, 205, 205, 205, 205, 205, 1178, 319, 205, 469, 205, 205, 205, 637, 205, 239, 205, 205, 964, 825, 205, 205, 508, 560, 1194, 205, 205, 1047, 205, 1066, 205, 205, 338, 205, 205, 1275, 588, 268]


def divide_dataset():
    print("=" * 60)
    print("Sensorless Drive Diagnosis Dataset Division")
    print("=" * 60)

    # Load dataset from text file (download to ../dataset/ first)
    dataset_path = "../dataset/Sensorless_drive_diagnosis.txt"
    if not os.path.exists(dataset_path):
        print(f"Error: {dataset_path} not found!")
        print("Please download from: https://archive.ics.uci.edu/ml/machine-learning-databases/00325/Sensorless_drive_diagnosis.txt")
        print(f"And save to: {dataset_path}")
        return
    
    print(f"Loading dataset from {dataset_path}...")
    data = np.loadtxt(dataset_path)
    
    # Split into features and labels
    X = data[:, :-1]  # First 48 columns are features
    y = data[:, -1].astype(int)   # Last column is label (1-11)
    
    # Convert to DataFrame for consistency with existing code
    feature_cols = [f'f{i}' for i in range(48)]
    X_df = pd.DataFrame(X, columns=feature_cols)
    y_df = pd.DataFrame({'class': y})
    
    data_df = pd.concat([X_df, y_df], axis=1)
    print(f"Total samples: {len(data_df)}")
    print(f"Number of features: {X.shape[1]}")
    print(f"Classes: {sorted(y_df['class'].unique())}")
    print(f"Class distribution:")
    for cls in sorted(y_df['class'].unique()):
        count = (y == cls).sum()
        print(f"  Class {cls}: {count} ({count/len(y)*100:.2f}%)")

    # Standardize features using statistics from the entire dataset
    print(f"\nStandardizing features...")
    means = X_df.mean()
    stds = X_df.std()
    print(f"Feature means range: [{means.min():.2f}, {means.max():.2f}]")
    print(f"Feature stds range: [{stds.min():.2f}, {stds.max():.2f}]")
    
    # Apply standardization: (x - mean) / std
    # Avoid division by zero
    for col in feature_cols:
        if stds[col] > 0:
            data_df[col] = (data_df[col] - means[col]) / stds[col]
        else:
            data_df[col] = data_df[col] - means[col]
    
    print("Standardization complete.")

    # Shuffle the data
    data_df = data_df.sample(frac=1, random_state=42).reset_index(drop=True)

    # 80/20 train-test split (no predefined split for this dataset)
    test_size = int(len(data_df) * 0.2)
    train_size = len(data_df) - test_size

    train_data = data_df.iloc[:train_size]
    test_data = data_df.iloc[train_size:]

    print(f"\nTrain size: {len(train_data)}")
    print(f"Test size: {len(test_data)}")

    output_folder = "../dataset"
    os.makedirs(output_folder, exist_ok=True)

    # Extract 2000 samples for public dataset from TRAIN set (not test)
    public_size = 2000
    public_indices = np.random.choice(len(train_data), public_size, replace=False)
    public_data = train_data.iloc[public_indices]
    worker_data = train_data.drop(train_data.index[public_indices])

    print(f"Public dataset size: {len(public_data)} (from train)")
    print(f"Worker train size: {len(worker_data)}")
    print(f"Test size (unchanged): {len(test_data)}")

    # Convert to tensors (subtract 1 from labels to make them 0-indexed)
    public_features = torch.tensor(public_data.iloc[:, :-1].values, dtype=torch.float32)
    public_labels = torch.tensor(public_data.iloc[:, -1].values, dtype=torch.long)
    public_labels = public_labels - 1  # Convert 1-11 to 0-10

    np.save(
        os.path.join(output_folder, "public_dataset.npy"),
        {"features": public_features, "labels": public_labels},
    )
    print(f"Saved public dataset to {output_folder}/public_dataset.npy")

    # Split training data among workers according to N_list
    data_splits = []
    remaining = len(worker_data)
    for i, n in enumerate(N_list):
        if i == len(N_list) - 1:
            n = remaining
        split_size = min(n, remaining)
        data_splits.append(split_size)
        remaining -= split_size

    splits = []
    start_idx = 0
    for split_size in data_splits:
        splits.append(worker_data.iloc[start_idx : start_idx + split_size])
        start_idx += split_size

    worker_folder = "../worker/dataset"
    os.makedirs(worker_folder, exist_ok=True)

    for i, data_split in enumerate(splits):
        worker_folder_path = os.path.join(worker_folder, f"w{i:02d}")
        os.makedirs(worker_folder_path, exist_ok=True)

        features = torch.tensor(data_split.iloc[:, :-1].values, dtype=torch.float32)
        labels = torch.tensor(data_split.iloc[:, -1].values, dtype=torch.long)
        labels = labels - 1  # Convert 1-11 to 0-10

        np.save(
            os.path.join(worker_folder_path, "train_data.npy"),
            {"features": features, "labels": labels},
        )

    print(f"\nCreated {len(splits)} worker datasets")
    print(f"Total worker samples: {sum(data_splits)}")
    print(f"Min worker samples: {min(data_splits)}")
    print(f"Max worker samples: {max(data_splits)}")

    # Save test dataset (full test set, unchanged)
    test_features = torch.tensor(
        test_data.iloc[:, :-1].values, dtype=torch.float32
    )
    test_labels = torch.tensor(test_data.iloc[:, -1].values, dtype=torch.long)
    test_labels = test_labels - 1  # Convert 1-11 to 0-10

    np.save(
        os.path.join(output_folder, "test_dataset.npy"),
        {"features": test_features, "labels": test_labels},
    )
    print(f"\nSaved test dataset to {output_folder}/test_dataset.npy")
    print("=" * 60)


if __name__ == "__main__":
    divide_dataset()

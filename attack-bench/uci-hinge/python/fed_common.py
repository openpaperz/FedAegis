import os
import torch
import numpy as np
from torch import nn
from torch.utils.data import TensorDataset, DataLoader

# Use consistent device selection
device = (
    "mps"
    if torch.backends.mps.is_available()
    else "cuda"
    if torch.cuda.is_available()
    else "cpu"
)

# Global constants for Sensorless Drive Diagnosis dataset
totalRound = 200
num_classes = 11
num_features = 48


def smooth_hinge_loss(outputs, labels):
    """
    Computes the Squared Smooth Hinge Loss.
    L(y, f(x)) = mean(max(0, 1 - y * f(x))^2)
    
    Args:
        outputs: Model predictions (logits), shape (batch_size, num_classes)
        labels: True class indices, shape (batch_size,)
    """
    batch_size = len(labels)
    # Convert labels to one-hot-like encoding where correct class is +1 and others are -1
    # Note: SVM typically works with +1/-1. For multi-class, we treat it as One-vs-All.
    # We want the score for the correct class to be > 1, and others doesn't matter as much in this specific formulation 
    # unless we define it strictly. 
    # However, a common multi-class hinge loss is sum_j!=y max(0, 1 + f_j - f_y).
    # But the user requested "Smooth Hinge Classifier" often implying binary or specific formulation.
    # Given the previous code used LinearSVC (One-vs-Rest), we will approximate that.
    # We will encourage the correct class to be > 1 and others to be < -1.
    
    y_onehot = -1 * torch.ones_like(outputs) 
    y_onehot[range(batch_size), labels] = 1
    
    # Squared Hinge Loss: mean(max(0, 1 - y_onehot * outputs)^2)
    loss = torch.mean(torch.clamp(1 - y_onehot * outputs, min=0) ** 2)
    return loss


def cal_asr(mm):
    """Calculate Attack Success Rate and Overall Accuracy from confusion matrix."""
    asr = sum(mm[:, 1]) / sum(sum(mm))
    right_num = 0
    for i in range(num_classes):
        right_num += mm[i, i]
    r_acc = right_num / sum(sum(mm))
    return asr, r_acc


def evaluate(data_loader, epoch, backdoor=False):
    """
    Evaluate the global model on the test set.
    """
    correct = 0
    total = 0
    test_loss = 0
    
    # Initialize model
    model = nn.Linear(num_features, num_classes)
    model_path = "../worker/model_cur/model.pt"
    
    if os.path.exists(model_path):
        # Load state_dict
        try:
            saved_data = torch.load(model_path, map_location="cpu")
            # Handle case where saved data might be wrapped or just state_dict
            if "state_dict" in saved_data:
                model.load_state_dict(saved_data["state_dict"])
            else:
                model.load_state_dict(saved_data)
        except Exception as e:
            print(f"Error loading model: {e}")
            
    model.eval()

    pre_matrix = np.zeros(num_classes * num_classes, dtype=int).reshape(num_classes, num_classes)

    with torch.no_grad():
        for X_t, y_t in data_loader:
            if not isinstance(X_t, torch.Tensor):
                X_t = torch.tensor(X_t, dtype=torch.float32)
            if not isinstance(y_t, torch.Tensor):
                y_t = torch.tensor(y_t, dtype=torch.long)
                
            if backdoor:
                # Backdoor logic: Add noise and flip label to target (0)
                noise = torch.rand_like(X_t) * 0.1
                X_t = X_t + noise
                # Flip label 1 to 0 (mimicking previous logic)
                y_t = torch.where(y_t == 1, torch.tensor(0), y_t)

            outputs = model(X_t)
            _, predictions = torch.max(outputs, 1)
            
            total += len(y_t)
            correct += (predictions == y_t).sum().item()

            for i in range(len(y_t)):
                if y_t[i] < num_classes and predictions[i] < num_classes:
                    pre_matrix[y_t[i], predictions[i]] += 1
                
            test_loss += smooth_hinge_loss(outputs, y_t).item() * len(y_t)

    accuracy = 100 * correct / total if total > 0 else 0
    avg_loss = test_loss / total if total > 0 else 0
    
    print(f"test A: {accuracy:6.4f} - test l: {avg_loss:6.4f}")

    return pre_matrix, accuracy, avg_loss


def main_loop(
    num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False
):
    # Initialize and save the starting model
    model = nn.Linear(num_features, num_classes)
    # Save as pure state_dict for simplicity
    torch.save(model.state_dict(), "../worker/model_cur/model.pt")

    epoch_acc = []
    epoch_loss = []
    
    for epoch in range(num_rows):
        trainer_list = train_matrix[epoch]

        # Train local models
        train(trainer_list, backdoor)

        # Validate (calculate scores for aggregation selection if needed)
        validate(epoch, trainer_list)

        # Aggregate local models
        aggregate(epoch, trainer_list)

        # Evaluate global model
        _, acc, loss = evaluate(test_loader, epoch, backdoor)
        epoch_acc.append(acc)
        epoch_loss.append(loss)

        if epoch % 20 == 0:
            print(f"---epoch{epoch:03d}---")

    return epoch_loss, epoch_acc


def main_loop_backdoor(
    num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor
):
    _, epoch_acc = main_loop(
        num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor
    )

    epoch = num_rows - 1
    mm, accuracy, _ = evaluate(test_loader, epoch, backdoor)
    if backdoor:
        asr, r_acc = cal_asr(mm)
        return asr, r_acc
    else:
        return accuracy


def recall_src_class(confusion_matrix, src_class):
    TP = confusion_matrix[src_class, src_class]
    FN = np.sum(confusion_matrix[src_class, :]) - TP
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0
    return recall


def main_loop_poison(
    num_rows, train_matrix, train, validate, aggregate, test_loader, src_class
):
    _, epoch_acc = main_loop(
        num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False
    )

    epoch = num_rows - 1
    mm, accuracy, _ = evaluate(test_loader, epoch, backdoor=False)
    return accuracy, recall_src_class(mm, src_class)


def plot_acc_loss(epoch_loss, epoch_acc):
    # Format for easy plotting/reading
    epoch_acc_str = [f"{v:.2f}" for i, v in enumerate(epoch_acc)]
    epoch_loss_str = [f"{v:.2f}" for i, v in enumerate(epoch_loss)]
    print(f"epoch_acc=[{', '.join(epoch_acc_str)}]")
    print(f"epoch_loss=[{', '.join(epoch_loss_str)}]")

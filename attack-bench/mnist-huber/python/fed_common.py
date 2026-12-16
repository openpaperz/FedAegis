import os
import torch
from torch import nn
import numpy as np
from torch.utils.data import TensorDataset

def cal_asr(mm):
    asr = sum(mm[:,1])/sum(sum(mm))
    right_num = 0
    for i in range(10):
        right_num+=mm[i][i]
    r_acc = right_num/sum(sum(mm))
    return asr,r_acc

def pseudo_huber_loss(outputs, labels, delta=1.0):
    """Pseudo-Huber loss with delta=1.0 (G-Lipschitz with G=1)"""
    batch_size = len(labels)
    y_onehot = -1 * torch.ones_like(outputs)
    y_onehot[range(batch_size), labels] = 1
    margin = 1 - y_onehot * outputs
    # Pseudo-Huber: delta^2 * (sqrt(1 + (margin/delta)^2) - 1)
    loss = torch.mean(delta**2 * (torch.sqrt(1 + (margin/delta)**2) - 1))
    return loss

def evaluate(data_loader,epoch, backdoor=False):
    correct = 0
    total = 0
    test_loss = 0
    data_size = len(data_loader.dataset)

    loaded_data = torch.load('../worker/model_cur/model.pt')
    W = loaded_data["W"].requires_grad_(False)
    b = loaded_data.get("b", torch.zeros(size=(W.shape[1],), dtype=torch.float32)).requires_grad_(False)

    pre_matrix = np.zeros(10*10,dtype=int).reshape(10,10)
    with torch.no_grad():
        for X_t,y_t in data_loader:
            if backdoor == True:
                X_t[:,:,24:,24:] = 1

            X_t = X_t.reshape(X_t.shape[0],784)

            if backdoor == True:
                indices = [i for i, x in enumerate(y_t) if x == 1]
                y_t = y_t[torch.LongTensor(list(set(range(y_t.size(0))) - set(indices)))]
                X_t = X_t[torch.LongTensor(list(set(range(X_t.size(0))) - set(indices)))]

            outputs = torch.matmul(X_t.reshape((-1, W.shape[0])), W) + b
            l = pseudo_huber_loss(outputs, y_t, delta=1.0)
            test_loss += l.item() * y_t.shape[0]
            _, predicted = torch.max(outputs.data, 1)
            total += y_t.shape[0]
            correct+= (predicted == y_t).sum()
            accuracy = 100 * correct/total 
            avg_loss = test_loss / total if total > 0 else 0

            for i in range(len(y_t)):
                pre_matrix[y_t[i],predicted[i]]+=1

    print(f"test A: {accuracy:6.4}-test l: {avg_loss:6.4}")

    return pre_matrix, accuracy, avg_loss

def main_loop(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor):
    num_inputs = 784
    num_outputs = 10
    # W = torch.zeros(size=(num_inputs, num_outputs), requires_grad=False, dtype=torch.float32)
    W = torch.normal(0, 0.01, size=(num_inputs, num_outputs)).requires_grad_(False)
    b = torch.zeros(size=(num_outputs,), requires_grad=False, dtype=torch.float32)
    model_cur_file_path = '../worker/model_cur/model.pt'
    torch.save({"W": W, "b": b}, model_cur_file_path)

    epoch_loss = []
    epoch_acc = []
    for epoch in range(num_rows):
        trainer_list = train_matrix[epoch]

        train(trainer_list, backdoor)
        all_features = []
        all_labels = []
        for trainer_id in trainer_list:
            worker_folder = os.path.join('../worker/dataset/', f'w{trainer_id:02d}')
            data = np.load(os.path.join(worker_folder, "train_data.npy"), allow_pickle=True).item()
            features = data["features"]
            labels = data["labels"]
            all_features.append(features)
            all_labels.append(labels)

        all_features = torch.cat(all_features, dim=0)
        all_labels = torch.cat(all_labels, dim=0)

        train_dataset = TensorDataset(all_features, all_labels)

        validate(epoch,trainer_list)

        aggregate(epoch,trainer_list)

        _, acc, loss = evaluate(test_loader, epoch, backdoor)
        epoch_acc.append(acc)
        epoch_loss.append(loss)

        if epoch%20==0:
            print(f"---epoch{epoch:03d}---")

    return epoch_loss, epoch_acc

def main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor):
    main_loop(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor)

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

def main_loop_poison(num_rows, train_matrix, train, validate, aggregate, test_loader, src_class):
    main_loop(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False)

    epoch = num_rows - 1
    mm, accuracy, _ = evaluate(test_loader, epoch, backdoor=False)
    return accuracy, recall_src_class(mm, src_class)

def plot_acc_loss(epoch_loss, epoch_acc):
    epoch_loss = [f'{(v.item() if hasattr(v, "item") else v):.2f}' for i, v in enumerate(epoch_loss) if (i+1) % 10 == 0]
    epoch_acc = [f'{(v.item() if hasattr(v, "item") else v):.2f}' for i, v in enumerate(epoch_acc) if (i+1) % 10 == 0]
    print(f"epoch_loss=[{', '.join(epoch_loss)}]\nepoch_acc=[{', '.join(epoch_acc)}]")

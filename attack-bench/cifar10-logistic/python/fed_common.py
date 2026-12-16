import os
import torch
from torch import nn
import numpy as np
from torch.utils.data import TensorDataset

# Global constants for CIFAR-10 dataset
num_inputs = 3072  # 32x32x3
num_outputs = 10   # 10 classes

def cal_asr(mm):
    asr = sum(mm[:,1])/sum(sum(mm))
    right_num = 0
    for i in range(10):
        right_num+=mm[i][i]
    r_acc = right_num/sum(sum(mm))
    return asr,r_acc

def softmax(X):
    X_exp = torch.exp(X)
    partition = X_exp.sum(1, keepdim=True)
    return X_exp / partition

def cross_entropy(y_hat, y):
    nllloss = nn.NLLLoss(reduction='sum')
    predict = torch.log(y_hat)
    return nllloss(predict, y)

def evaluate(data_loader,epoch, backdoor=False):
    correct = 0
    total = 0
    test_loss = 0
    data_size = len(data_loader.dataset)

    loaded_data = torch.load('../worker/model_cur/model.pt')
    W = loaded_data["W"].requires_grad_(False)

    pre_matrix = np.zeros(10*10,dtype=int).reshape(10,10)
    with torch.no_grad():
        for X_t,y_t in data_loader:
            if backdoor == True:
                X_t[:,:,24:,24:] = 1

            X_t = X_t.reshape(X_t.shape[0], num_inputs)

            if backdoor == True:
                # Find the indices of elements equal to 1 to calculate the success rate of predicting poisoned samples as class 1.
                indices = [i for i, x in enumerate(y_t) if x == 1]
                # Remove elements equal to 1 to create a new array.
                y_t = y_t[torch.LongTensor(list(set(range(y_t.size(0))) - set(indices)))]
                X_t = X_t[torch.LongTensor(list(set(range(X_t.size(0))) - set(indices)))]

            outputs = softmax(torch.matmul(X_t.reshape((-1, W.shape[0])), W))
            l = cross_entropy(outputs, y_t)
            test_loss += l
            _, predicted = torch.max(outputs.data, 1)
            total += y_t.shape[0]
            correct+= (predicted == y_t).sum()
            accuracy = 100 * correct/total

            for i in range(len(y_t)):
                pre_matrix[y_t[i],predicted[i]]+=1

    print(f"test A: {accuracy:6.4}-test l: {test_loss/data_size:6.4}")

    # for i in range(10):
    #     for j in range(10):
    #         print(f'{pre_matrix[i,j]:4} ',end='')
    #     print()
    return pre_matrix, accuracy, test_loss/data_size

def main_loop(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor):
    W = torch.zeros(size=(num_inputs, num_outputs), requires_grad=False, dtype=torch.float32)
    model_cur_file_path = '../worker/model_cur/model.pt'
    torch.save({"W": W}, model_cur_file_path)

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
        # calculate asr and r_acc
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
    # calculate recall from mm
    return accuracy, recall_src_class(mm, src_class)

# for plot accuracy and loss
def plot_acc_loss(epoch_loss, epoch_acc):
    epoch_loss = [f'{v.item():.2f}' for i, v in enumerate(epoch_loss) if (i+1) % 10 == 0]
    epoch_acc = [f'{v.item():.2f}' for i, v in enumerate(epoch_acc) if (i+1) % 10 == 0]
    print(f"epoch_loss=[{', '.join(epoch_loss)}]\nepoch_acc=[{', '.join(epoch_acc)}]")

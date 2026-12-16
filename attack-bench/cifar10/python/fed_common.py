import os
import torch
from torch import nn
import torch.nn.functional as F
import numpy as np
from torch.utils.data import TensorDataset, DataLoader

device = 'mps' if torch.backends.mps.is_available() else 'cuda' if torch.cuda.is_available() else 'cpu'
totalRound = 200

class CNNCifar(nn.Module):
    def __init__(self):
        super(CNNCifar, self).__init__()
        self.conv1 = nn.Conv2d(3, 6, 5)
        self.pool = nn.MaxPool2d(2, 2)
        self.conv2 = nn.Conv2d(6, 16, 5)
        self.fc1 = nn.Linear(16 * 5 * 5, 120)
        self.fc2 = nn.Linear(120, 84)
        self.fc3 = nn.Linear(84, 10)

        self.total_params_num = sum(p.numel() for p in self.parameters())

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x))) # Input dimensions: 3*32*32->6*28*28->6*14*14.
        x = self.pool(F.relu(self.conv2(x))) # 6*14*14->16*10*10->16*5*5
        x = x.view(-1, 16 * 5 * 5)#Flatten to one dimension.
        x = F.relu(self.fc1(x))#16*5*5->120
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return F.log_softmax(x, dim=1)

    def add_noise(self, sigma_std, lr):
        noise = torch.normal(0, sigma_std, size=(self.total_params_num,))
        start = 0
        with torch.no_grad():
            for param in self.parameters():
                param_size = param.numel()
                param_noise = noise[start:start + param_size].reshape(param.shape).to(device)
                param.add_(param_noise*lr)
                start += param_size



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
# Calculate accuracy.
def evaluatelogi(data_loader,epoch, backdoor=False):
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

            X_t = X_t.reshape(X_t.shape[0],784)

            if backdoor == True:
                # Find the indices of elements equal to 1.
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

def evaluate(data_loader,epoch, backdoor=False):
    correct = 0
    total = 0
    test_loss = 0
    data_size = len(data_loader.dataset)
    criterion = nn.CrossEntropyLoss()
    model = CNNCifar().to(device)
    model.load_state_dict(torch.load('../worker/model_cur/model.pt', map_location=device))

    pre_matrix = np.zeros(10*10,dtype=int).reshape(10,10)
    #model.eval()
    with torch.no_grad():
        for X_t,y_t in data_loader:
            X_t,y_t = X_t.to(device), y_t.to(device)

            if backdoor == True:
                X_t[:,:,28:,28:] = 1

            # X_t = X_t.reshape(X_t.shape[0],784)

            # X_t=torch.unbind(X_t)
            if backdoor == True:
                # Find the indices of elements equal to 1.
                indices = [i for i, x in enumerate(y_t) if x == 1]
                # Remove elements equal to 1 to create a new array.
                y_t = y_t[torch.LongTensor(list(set(range(y_t.size(0))) - set(indices)))]
                X_t = X_t[torch.LongTensor(list(set(range(X_t.size(0))) - set(indices)))]

            model.eval()
            # X_t=torch.stack(X_t)
            outputs = model(X_t)
            test_loss += criterion(outputs,y_t).item()*(X_t.shape[0])
            _, predicted = torch.max(outputs, 1)
            # print(predicted)
            total += y_t.shape[0]
            # correct+= (predicted == y_t).sum()
            correct += torch.sum(torch.eq(predicted, y_t)).item()
            accuracy = 100 * correct/total

            for i in range(len(y_t)):
                pre_matrix[y_t[i],predicted[i]]+=1

    recall = recall_src_class(pre_matrix, 0)
    print(f"test A: {accuracy:6.4}-test l: {test_loss/data_size:6.4}. recall: {recall:6.4}")

    # for i in range(10):
    #     for j in range(10):
    #         print(f'{pre_matrix[i,j]:4} ',end='')
    #     print()
    return pre_matrix, accuracy, test_loss/data_size

# main_loop is the training entry point; each epoch trains all workers once.
def main_loop(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor, src_class=None):
    #Initialize the tensor.
    model_cur_file_path = '../worker/model_cur/model.pt'
    model = CNNCifar().to(device)
    print("== reset global model! ==")
    torch.save(model.state_dict(), model_cur_file_path)

    epoch_loss = []
    epoch_acc = []
    epoch_recall = []
    for epoch in range(num_rows):#num_rows is the number of training rounds.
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

        train_dataset = TensorDataset(all_features, all_labels)#Appears to be unused.

        validate(epoch,trainer_list)

        aggregate(epoch,trainer_list)

        pre_matrix, acc, loss = evaluate(test_loader, epoch, backdoor)

        epoch_acc.append(acc)
        epoch_loss.append(loss)
        if src_class is not None:
            recall = recall_src_class(pre_matrix, src_class)
            epoch_recall.append(recall)

        if epoch%20==0:
            print(f"---epoch{epoch:03d}---")

    return epoch_loss, epoch_acc

def main_loop_backdoor(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor):
    epoch_loss, epoch_acc = main_loop(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor)

    epoch = num_rows - 1
    mm, accuracy, _ = evaluate(test_loader, epoch, backdoor)
    # calculate asr and r_acc
    asr, r_acc = cal_asr(mm)
    if backdoor:
        return asr, r_acc, epoch_loss, epoch_acc
    else:
        return accuracy, asr, r_acc

def recall_src_class(confusion_matrix, src_class):
    TP = confusion_matrix[src_class, src_class]
    FN = np.sum(confusion_matrix[src_class, :]) - TP
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0

    return recall

def main_loop_poison(num_rows, train_matrix, train, validate, aggregate, test_loader, src_class):
    main_loop(num_rows, train_matrix, train, validate, aggregate, test_loader, backdoor=False, src_class=src_class)

    epoch = num_rows - 1
    mm, accuracy, _ = evaluate(test_loader, epoch, backdoor=False)
    print(mm)
    # calculate recall from mm
    return accuracy, recall_src_class(mm, src_class)

# for plot accuracy and loss(float)
def plot_acc_loss(epoch_loss, epoch_acc):
    # epoch_loss = [f'{v:.2f}' for i, v in enumerate(epoch_loss) if (i+1) % 10 == 0]
    # epoch_acc = [f'{v:.2f}' for i, v in enumerate(epoch_acc) if (i+1) % 10 == 0]
    epoch_loss = [f'{v:.2f}' for i, v in enumerate(epoch_loss)]
    epoch_acc = [f'{v:.2f}' for i, v in enumerate(epoch_acc)]
    print(f"epoch_loss=[{', '.join(epoch_loss)}]\nepoch_acc=[{', '.join(epoch_acc)}]")

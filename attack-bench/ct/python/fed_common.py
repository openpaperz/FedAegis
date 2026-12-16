
# for plot
def plot_acc_loss(epoch_train_loss, epoch_test_loss):
    epoch_train_loss = [f'{v:.2f}' for i, v in enumerate(epoch_train_loss) if (i+1) % 10 == 0]
    epoch_test_loss = [f'{v:.2f}' for i, v in enumerate(epoch_test_loss) if (i+1) % 10 == 0]
    print(f"epoch_train_loss=[{', '.join(epoch_train_loss)}]\nepoch_test_loss=[{', '.join(epoch_test_loss)}]")


def myp(ss,ll):
    # for i in range(len(ll)):
    #     ll[i] /= 100
    print(f'{ss} = [{ll[10]:6.3f}',end='')
    for i in range(11, len(ll)):
        if i%10 ==0:
            print(f',{ll[i]:6.3f}',end='')
    print(f',{ll[-1]:6.3f}];')
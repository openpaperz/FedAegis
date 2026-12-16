### Experimental Tasks
Implement CIFAR-10 classification using a CNN, referring to the CNN implementation in `ref/`. Follow the implementation in `mnist/` (which uses logistic regression for MNIST classification, whereas CIFAR-10 requires a CNN) and complete the following tasks:
- [ ] Split the data into 80% training data and 20% test data. Divide the training set into 100 partitions for 100 workers and save them in `worker/dataset/`. Use the test set for evaluation in `evaluate`.
- [ ] Run `base_*.py` for basic training with noise and evaluation. Output the training loss and test accuracy sequences, and use MATLAB to generate plots similar to `ref/add_80_nonatt_train_ct.pdf` and `ref/add_80_nonatt_test_mnist.pdf`. Run:
```python
python base_*.py 30 30
```
- [ ] Run `poison_*.py` for training and evaluation under poisoning attacks. Output the accuracy and recall sequences for the label mappings `0 -> 1`, `8 -> 2`, and `4 -> 9`. Use MATLAB to generate plots similar to `ref/recall.pdf`, and record the accuracy values for inclusion in the results table. Run:
```python
python poison_*.py 0 1
python poison_*.py 8 2
python poison_*.py 4 9
```
- [ ] Run `backdoor_*.py` for training and evaluation under backdoor attacks. Output the C-Acc, ASR, and R-Acc sequences, and use MATLAB to generate plots similar to `ref/backdoor.jpg`. MNIST uses 28x28 grayscale images, so the original backdoor trigger sets the bottom-right 4x4 patch to 1 (white). CIFAR-10 uses 32x32 color images; also set the bottom-right 4x4 patch to white, accounting for the additional color channels. Run:
```python
python backdoor_*.py 30 30
```

Update the `train` and `evaluate` methods in each file to replace the original logistic regression implementation. Copy the code from `mnist/python/` into the files with the same names in `cifar10/python/`, then adapt it for the CNN.

For the CIFAR-10 CNN implementation, refer to the `CNNCifar` class in `ref/Federated-Learning-PyTorch/src/models.py`.

For MATLAB plotting, refer to the code in `ref/matlab/`.

### Experimental Environment
- Python 3.8
- PyTorch 1.12

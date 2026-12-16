# UCI-Hinge Federated Learning Attack Benchmarks

This directory contains federated learning experiments using the Statlog Shuttle dataset with a smooth hinge classifier.

## Dataset

- **Source**: UCI Statlog Shuttle (ID: 148)
- **Total Samples**: 58,000
- **Features**: 7 numerical attributes
- **Classes**: 7 (shuttle radiation flow states)

## Data Allocation

- **Training Set**: 43,500 samples
- **Test Set**: 14,500 samples
- **Public Dataset**: 2,000 samples (from test set)
- **Worker Data**: 43,500 samples (distributed to 100 workers)
- **Min Worker Samples**: 200

## Setup

```bash
cd uci-hinge/python

# Install dependencies
pip install torch numpy pandas scikit-learn ucimlrepo

# Prepare directories
mkdir -p ../dataset ../worker/dataset ../worker/model_cur ../worker/model_val ../worker/model_update

# Download and divide dataset
python divide_dataset.py
```

## Experiments

### Base Training (No Attack)

```bash
python base_fedavg.py <bnum> <bper>
python base_krum.py <bnum> <bper>
python base_myagg.py <bnum> <bper>
python base_udp.py <bnum> <bper>
```

Parameters:
- `bnum`: Number of malicious workers (0-100)
- `bper`: Percentage of poisoned samples (0-100)

### Poisoning Attack (Label Flipping)

```bash
python poison_fedavg.py <src> <tar>
python poison_krum.py <src> <tar>
```

Parameters:
- `src`: Source class label (0-6)
- `tar`: Target class label (0-6)

### Backdoor Attack

```bash
python backdoor_fedavg.py <bnum> <bper>
```

## Key Differences from MNIST

| Aspect | MNIST | UCI-SVM |
|--------|-------|---------|
| Model | Logistic Regression | Smooth Hinge Classifier |
| Features | 784 (28x28 image) | 7 numerical |
| Classes | 10 (digits) | 7 (shuttle states) |
| Data Type | Image | Tabular |
| Total Samples | 70,000 | 58,000 |
| N_list Sum | 58,000 | 43,500 |

## Aggregation Methods

- **FedAvg**: Simple averaging of model updates
- **Krum**: Byzantine-resistant aggregation using pairwise distances
- **MyAgg**: Custom aggregation method
- **UDP**: Untargeted poisoning defense

## Output

Results are saved to:
- `../worker/model_cur/model.pt` - Global model
- `../worker/model_update/w{xx}.pt` - Worker model updates
- `../worker/model_val/mid_score_{xx}.json` - Validation scores

## Latency & Validation Simulation — README

This repository contains experiments for measuring consensus-layer latency (Go simulations) and local validation/aggregation latency in federated learning (Python scripts). It helps compare protocols and aggregation strategies with respect to latency and scalability.

Repository layout

- `consensus-simulation/` — Go-based consensus simulators (contains `fedaegis/` and `spdl/`).
- `trainer-validate-latency/` — local validation & aggregation experiments:
  - `trainer-validate-latency/python/` — Python scripts (`base_spdl.py`, `base_myagg.py`, `fed_common.py`, ...).
  - `trainer-validate-latency/worker/` — current model and trainers' updates (`model_cur/`, `model_update/`).
  - `trainer-validate-latency/dataset/` — public dataset or MNIST (`public_dataset.npy` or `MNIST/`).
- `plot/` — plotting scripts (MATLAB: `plot_consensus.m`, `plot_local.m`).

Goals

- Measure and compare completion time of Fedaegis vs SPDL/PBFT consensus protocols under different node scales.
- Measure the latency of local validation + aggregation in federated learning, and combine with consensus latency for end-to-end analysis.

Dependencies

- Go (recommended 1.16+)
- Python 3.8+ with `torch`, `torchvision`, `numpy`

Install (example)

```bash
python3 -m pip install --user torch torchvision numpy
```

How to run

1) Consensus simulation (Go)

Fedaegis:

```bash
cd consensus-simulation/fedaegis
go run main.go
```

Generates `output_my.txt` with average times per configuration.

SPDL / PBFT:

```bash
cd consensus-simulation/spdl
go run main.go
```

Generates `output_spdl.txt`.

Note: `main.go` files include `round` and `count` variables to control experiment size and repetitions; reduce them to speed up debugging.

2) Local validation & aggregation (Python)

```bash
cd trainer-validate-latency/python
python3 base_spdl.py
python3 base_myagg.py
```

Each script prints the average validation+aggregation time for different trainer counts (e.g. 10, 20, ...), followed by a result list.

Required files for Python scripts

- `trainer-validate-latency/worker/model_cur/model.pt` — current model (torch checkpoint with key `"W"`).
- `trainer-validate-latency/worker/model_update/wXX.pt` — trainers' updates (`w00.pt`, `w01.pt`, ...).
- `trainer-validate-latency/dataset/public_dataset.npy` or MNIST data (used for validator scoring).

Quick testing tips

- Default `times = 1000` is large for stable averages; set it to 1–10 for quick tests.
- If you lack real `.pt` files, download or generate lightweight example checkpoints to validate the pipeline.

Visualization

Use the MATLAB scripts in `plot/` or export outputs to CSV and plot with Python/matplotlib.

Common issues

- Long runs: reduce `times`, `round`, or the `trainer_nums` range.
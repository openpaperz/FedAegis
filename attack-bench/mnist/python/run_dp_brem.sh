#!/bin/bash

OUT="../plot/dp_brem_result.txt"

{
    echo "=========================================="
    echo "MNIST DP-BREM Attack Benchmarks"
    echo "=========================================="
    echo ""

    # Base training experiment
    echo ">>> Running base training experiment..."
    python base_dp_brem.py 30 30
    echo "<base_dp_brem done>"

    echo ""
    echo ">>> Running poisoning attack experiments..."

    # Poisoning attacks (src->tar classes)
    python poison_dp_brem.py 0 1
    echo "<poison_dp_brem 0 1 ----------------------------"

    python poison_dp_brem.py 8 2
    echo "<poison_dp_brem 8 2 ----------------------------"

    python poison_dp_brem.py 4 9
    echo "<poison_dp_brem 4 9 ----------------------------"

    echo ""
    echo ">>> Running backdoor attack experiment..."
    python backdoor_dp_brem.py 30 30
    echo "<backdoor_dp_brem done>"

    echo ""
    echo "=========================================="
    echo "DP-BREM experiments completed!"
    echo "=========================================="
} 2>&1 | tee "$OUT"

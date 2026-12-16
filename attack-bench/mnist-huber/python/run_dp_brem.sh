#!/bin/bash

# Run all MNIST Hinge DP-BREM experiments
# Run from mnist-huber/python/

OUT="../plot/dp_brem_result.txt"

{
    echo "=========================================="
    echo "MNIST Hinge DP-BREM Attack Benchmarks"
    echo "=========================================="
    echo ""

    # Base training experiments
    echo ">>> Running DP-BREM base training experiments..."
    python base_dp_brem.py 30 30
    echo "<base_dp_brem done>"

    echo ""
    echo ">>> Running DP-BREM poisoning attack experiments..."

    # Poisoning attacks (src->tar classes 0-6)
    python poison_dp_brem.py 0 1
    echo "<poison_dp_brem 0->1 done>"

    python poison_dp_brem.py 2 4
    echo "<poison_dp_brem 2->4 done>"

    python poison_dp_brem.py 3 5
    echo "<poison_dp_brem 3->5 done>"

    echo ""
    echo ">>> Running DP-BREM backdoor attack experiments..."
    python backdoor_dp_brem.py 30 30
    echo "<backdoor_dp_brem done>"

    echo ""
    echo "=========================================="
    echo "DP-BREM experiments completed!"
    echo "=========================================="
} 2>&1 | tee "$OUT"

echo ""
echo "=========================================="
echo "All DP-BREM experiments completed!"
echo "=========================================="
echo ""
echo "Results saved to: $OUT"

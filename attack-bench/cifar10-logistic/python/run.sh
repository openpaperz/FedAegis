#!/bin/bash

# Run CIFAR-10 Logistic Regression experiments
# Run from cifar10-logistic/python/

OUT="../plot/result.txt"

{
    echo "=========================================="
    echo "CIFAR-10 Logistic Regression Experiments"
    echo "=========================================="
    echo ""

    python base_myagg.py 30 30
    echo "<base_myagg ----------------------------"
    python base_fedavg.py 30 30
    echo "<base_fedavg ----------------------------"
    python base_krum.py 30 30
    echo "<base_krum ----------------------------"
    python base_udp.py 30 30
    echo "<base_udp ----------------------------"

    python poison_myagg.py 0 1
    echo "<poison_myagg 0 1 ----------------------------"
    python poison_fedavg.py 0 1
    echo "<poison_fedavg 0 1 ----------------------------"
    python poison_krum.py 0 1
    echo "<poison_krum 0 1 ----------------------------"
    python poison_udp.py 0 1
    echo "<poison_udp 0 1 ----------------------------"

    python poison_myagg.py 8 2
    echo "<poison_myagg 8 2 ----------------------------"
    python poison_fedavg.py 8 2
    echo "<poison_fedavg 8 2 ----------------------------"
    python poison_krum.py 8 2
    echo "<poison_krum 8 2 ----------------------------"
    python poison_udp.py 8 2
    echo "<poison_udp 8 2 ----------------------------"

    python poison_myagg.py 4 9
    echo "<poison_myagg 4 9 ----------------------------"
    python poison_fedavg.py 4 9
    echo "<poison_fedavg 4 9 ----------------------------"
    python poison_krum.py 4 9
    echo "<poison_krum 4 9 ----------------------------"
    python poison_udp.py 4 9
    echo "<poison_udp 4 9 ----------------------------"

    python backdoor_myagg.py 30 30
    echo "<backdoor_myagg ----------------------------"
    python backdoor_fedavg.py 30 30
    echo "<backdoor_fedavg ----------------------------"
    python backdoor_krum.py 30 30
    echo "<backdoor_krum ----------------------------"
    python backdoor_udp.py 30 30
    echo "<backdoor_udp ----------------------------"

    echo ""
    echo "=========================================="
    echo "Main experiments completed!"
    echo "=========================================="
} 2>&1 | tee "$OUT"

echo ""
echo ">>> Running free (noise-free) experiments..."
bash run_free_myagg.sh

echo ""
echo "=========================================="
echo "All experiments completed!"
echo "=========================================="
echo ""
echo "Results saved to: $OUT"

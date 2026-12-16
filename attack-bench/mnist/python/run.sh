#!/bin/bash

OUT="../plot/result.txt"

{
    echo "=========================================="
    echo "Mnist logistic Federated Learning Attack Benchmarks"
    echo "=========================================="
    echo ""

    # Base training experiments
    echo ">>> Running base training experiments..."
    python base_myagg.py 30 30
    echo "<base_myagg done>"
    python base_fedavg.py 30 30
    echo "<base_fedavg done>"
    python base_krum.py 30 30
    echo "<base_krum done>"
    python base_udp.py 30 30
    echo "<base_udp done>"

    echo ""
    echo ">>> Running poisoning attack experiments..."

    # Poisoning attacks (src->tar classes 0-6)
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

    echo ""
    echo ">>> Running backdoor attack experiments..."
    python backdoor_myagg.py 30 30
    echo "<backdoor_myagg done>"
    python backdoor_fedavg.py 30 30
    echo "<backdoor_fedavg done>"
    python backdoor_krum.py 30 30
    echo "<backdoor_krum done>"
    python backdoor_udp.py 30 30
    echo "<backdoor_udp done>"

    echo ""
    echo "=========================================="
    echo "Main experiments completed!"
    echo "=========================================="
} 2>&1 | tee "$OUT"
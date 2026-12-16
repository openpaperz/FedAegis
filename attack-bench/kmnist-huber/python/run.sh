#!/bin/bash

# Run all MNIST Hinge experiments
# Run from uci-hinge/python/

OUT="../plot/result.txt"

{
    echo "=========================================="
    echo "MNIST Hinge Federated Learning Attack Benchmarks"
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
    echo "<poison_myagg 0->1 done>"
    python poison_fedavg.py 0 1
    echo "<poison_fedavg 0->1 done>"
    python poison_krum.py 0 1
    echo "<poison_krum 0->1 done>"
    python poison_udp.py 0 1
    echo "<poison_udp 0->1 done>"

    python poison_myagg.py 2 4
    echo "<poison_myagg 2->4 done>"
    python poison_fedavg.py 2 4
    echo "<poison_fedavg 2->4 done>"
    python poison_krum.py 2 4
    echo "<poison_krum 2->4 done>"
    python poison_udp.py 2 4
    echo "<poison_udp 2->4 done>"

    python poison_myagg.py 3 5
    echo "<poison_myagg 3->5 done>"
    python poison_fedavg.py 3 5
    echo "<poison_fedavg 3->5 done>"
    python poison_krum.py 3 5
    echo "<poison_krum 3->5 done>"
    python poison_udp.py 3 5
    echo "<poison_udp 3->5 done>"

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

# Run free (noise-free) experiments
echo ""
echo ">>> Running free (noise-free) experiments..."
bash run_free_myagg.sh

echo ""
echo "=========================================="
echo "All experiments completed!"
echo "=========================================="
echo ""
echo "Results saved to: $OUT"

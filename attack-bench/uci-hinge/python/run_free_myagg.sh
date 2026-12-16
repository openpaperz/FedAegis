#!/bin/bash
# Batch run free (noise-free) experiments and write results to plot/free_result.txt
# Run from uci-hinge/python/

echo "=========================================="
echo "UCI-SVM Free (Noise-Free) Experiments"
echo "=========================================="
echo ""

OUT="../plot/free_result.txt"

{
    echo "Free Experiments (No DP Noise)"
    echo "=============================="
    echo ""
    echo "Note: These experiments use sigma_std=0 for no differential privacy noise"
    echo ""

    echo "Base training..."
    python base_free_myagg.py 30 30
    echo "<base_free_myagg done>"
    echo ""

    echo "Poisoning attacks..."
    python poison_free_myagg.py 0 1
    echo "<poison_free_myagg 0->1 done>"
    echo ""

    python poison_free_myagg.py 2 4
    echo "<poison_free_myagg 2->4 done>"
    echo ""

    python poison_free_myagg.py 3 5
    echo "<poison_free_myagg 3->5 done>"
    echo ""

    echo "Backdoor attacks..."
    python backdoor_free_myagg.py 30 30
    echo "<backdoor_free_myagg done>"
    echo ""

    echo "=============================="
    echo "All free experiments completed!"
    echo "=============================="
} 2>&1 | tee "$OUT"

echo ""
echo "Results saved to: $OUT"

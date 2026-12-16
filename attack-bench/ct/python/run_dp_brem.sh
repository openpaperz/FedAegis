#!/bin/bash

# Run CT dataset DP-BREM experiments
# Run from ct/python/

OUT="../plot/dp_brem_result2.txt"

{
    echo "=========================================="
    echo "CT Dataset DP-BREM Experiments"
    echo "=========================================="
    echo ""

    echo ">>> Running DP-BREM base training..."
    python dp_brem.py
    echo "<dp_brem done>"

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

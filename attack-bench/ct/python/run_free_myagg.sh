#!/bin/bash
# Batch run free_myagg (noise-free) and write results to plot/free_myagg_result.txt
# Run from ct/python/

OUT="../plot/free_myagg_result.txt"

{
python free_myagg.py
echo "<free_myagg ----------------------------"
} 2>&1 | tee "$OUT"

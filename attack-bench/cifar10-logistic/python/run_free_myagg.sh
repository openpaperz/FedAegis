#!/bin/bash
# Batch run free_myagg (noise-free) scripts and write results to plot/free_myagg_result.txt
# Run from mnist/python/

OUT="../plot/free_myagg_result.txt"

{
python base_free_myagg.py 30 30
echo "<base_free_myagg ----------------------------"

python poison_free_myagg.py 0 1
echo "<poison_free_myagg 0 1 ----------------------------"

python poison_free_myagg.py 8 2
echo "<poison_free_myagg 8 2 ----------------------------"

python poison_free_myagg.py 4 9
echo "<poison_free_myagg 4 9 ----------------------------"

python backdoor_free_myagg.py 30 30
echo "<backdoor_free_myagg ----------------------------"
} 2>&1 | tee "$OUT"

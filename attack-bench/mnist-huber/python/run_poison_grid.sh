#!/bin/bash
# Grid run for poisoning attacks (all src->tar combinations)
# Run from uci-hinge/python/

OUT="../plot/poison_grid_result.txt"

# Methods to run (edit if needed)
METHODS=(myagg fedavg krum udp)

# Source and target class lists (0-6 for Statlog Shuttle)
SRC_LIST=(0 1 2 3 4 5 6)
TAR_LIST=(0 1 2 3 4 5 6)

{
    echo "=========================================="
    echo "UCI-Hinge Poisoning Grid Search"
    echo "=========================================="
    echo ""

    echo "Methods: ${METHODS[*]}"
    echo "Sources: ${SRC_LIST[*]}"
    echo "Targets: ${TAR_LIST[*]}"
    echo ""

    for src in "${SRC_LIST[@]}"; do
        for tar in "${TAR_LIST[@]}"; do
            if [ "$src" -eq "$tar" ]; then
                continue
            fi

            echo "--- Poisoning: ${src} -> ${tar} ---"
            for method in "${METHODS[@]}"; do
                script="poison_${method}.py"
                echo "Running ${script} ${src} ${tar}"
                python "$script" "$src" "$tar"
                echo "<${script} ${src}->${tar} done>"
                echo ""
            done
        done
    done

    echo "=========================================="
    echo "Poisoning grid search completed!"
    echo "=========================================="
} 2>&1 | tee "$OUT"

echo ""
echo "Results saved to: $OUT"

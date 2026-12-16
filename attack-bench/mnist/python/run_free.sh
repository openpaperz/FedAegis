#!/bin/bash

# python base_free_fedavg.py 30 30
# echo "<base_free_fedavg ----------------------------"

# python backdoor_free_fedavg.py 30 30
# echo "<backdoor_free_fedavg ----------------------------"

python poison_free_fedavg.py 0 1
echo "<poison_free_fedavg 0 1 ----------------------------"

python poison_free_fedavg.py 8 2
echo "<poison_free_fedavg 8 2 ----------------------------"

python poison_free_fedavg.py 4 9
echo "<poison_free_fedavg 4 9 ----------------------------"
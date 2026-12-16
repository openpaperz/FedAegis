#!/bin/bash

#python base_myagg.py 30 30
#echo "<base_myagg ----------------------------"
#python base_fedavg.py 30 30
#echo "<base_fedavg ----------------------------"
#python base_krum.py 30 30
#echo "<base_krum ----------------------------"
#python base_udp.py 30 30
#echo "<base_udp ----------------------------"
#
#python poison_myagg.py 0 1
#echo "<poison_myagg 0 1 ----------------------------"
#python poison_fedavg.py 0 1
#echo "<poison_fedavg 0 1 ----------------------------"
#python poison_krum.py 0 1
#echo "<poison_krum 0 1 ----------------------------"
#python poison_udp.py 0 1
#echo "<poison_udp 0 1 ----------------------------"
#
#python poison_myagg.py 8 2
#echo "<poison_myagg 8 2 ----------------------------"
#python poison_fedavg.py 8 2
#echo "<poison_fedavg 8 2 ----------------------------"
#python poison_krum.py 8 2
#echo "<poison_krum 8 2 ----------------------------"
#python poison_udp.py 8 2
#echo "<poison_udp 8 2 ----------------------------"

#python poison_myagg.py 4 6
#echo "<poison_myagg 4 6 ----------------------------"
#python poison_fedavg.py 4 6
#echo "<poison_fedavg 4 6 ----------------------------"
#python poison_krum.py 4 6
#echo "<poison_krum 4 6 ----------------------------"
#python poison_udp.py 4 6
#echo "<poison_udp 4 6 ----------------------------"

#python backdoor_myagg.py 30 30
#echo "<backdoor_myagg ----------------------------"
python backdoor_fedavg.py 30 30
echo "<backdoor_fedavg ----------------------------"
python backdoor_krum.py 30 30
echo "<backdoor_krum ----------------------------"
python backdoor_udp.py 30 30
echo "<backdoor_udp ----------------------------"
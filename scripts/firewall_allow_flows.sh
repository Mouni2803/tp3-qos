#!/usr/bin/env bash
set -euo pipefail

CHAIN=TP3_QOS_FW

iptables -N "$CHAIN" 2>/dev/null || true
iptables -F "$CHAIN"
iptables -C FORWARD -j "$CHAIN" 2>/dev/null || iptables -I FORWARD 1 -j "$CHAIN"

iptables -A "$CHAIN" -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A "$CHAIN" -p icmp -j ACCEPT
iptables -A "$CHAIN" -p tcp -d 10.0.5.21 --dport 5201 -j ACCEPT
iptables -A "$CHAIN" -p udp -d 10.0.5.21 --dport 5201 -j ACCEPT
iptables -A "$CHAIN" -p tcp -d 10.0.5.22 --dport 5202 -j ACCEPT
iptables -A "$CHAIN" -p udp -d 10.0.5.22 --dport 5202 -j ACCEPT
iptables -A "$CHAIN" -p tcp -d 10.0.5.23 --dport 5203 -j ACCEPT
iptables -A "$CHAIN" -j DROP

echo "Firewall configured for iperf3 control and test traffic"

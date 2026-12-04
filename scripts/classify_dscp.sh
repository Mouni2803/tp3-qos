#!/bin/sh
set -eu

TABLE=mangle
CHAIN=TP3_QOS_MARK

iptables -t "$TABLE" -N "$CHAIN" 2>/dev/null || true
iptables -t "$TABLE" -F "$CHAIN"
iptables -t "$TABLE" -C FORWARD -j "$CHAIN" 2>/dev/null || \
    iptables -t "$TABLE" -I FORWARD 1 -j "$CHAIN"

iptables -t "$TABLE" -A "$CHAIN" -p udp -d 10.0.5.21 --dport 5201 \
    -j DSCP --set-dscp 46
iptables -t "$TABLE" -A "$CHAIN" -p icmp -d 10.0.5.21 \
    -j DSCP --set-dscp 46
iptables -t "$TABLE" -A "$CHAIN" -p udp -d 10.0.5.22 --dport 5202 \
    -j DSCP --set-dscp 34
iptables -t "$TABLE" -A "$CHAIN" -p tcp -d 10.0.5.23 --dport 5203 \
    -j DSCP --set-dscp 0

echo "DSCP marking configured"

#!/bin/sh
set -eu

DEV=g1-eth1

tc qdisc del dev "$DEV" root 2>/dev/null || true
tc qdisc add dev "$DEV" root handle 1: htb default 30
tc class add dev "$DEV" parent 1: classid 1:1 htb rate 10mbit ceil 10mbit

# VoIP: highest priority
tc class add dev "$DEV" parent 1:1 classid 1:10 htb \
    rate 1mbit ceil 10mbit prio 0

# Video: next priority
tc class add dev "$DEV" parent 1:1 classid 1:20 htb \
    rate 3mbit ceil 10mbit prio 1

# Bulk: lowest priority; default class
tc class add dev "$DEV" parent 1:1 classid 1:30 htb \
    rate 1mbit ceil 10mbit prio 2

# Match DSCP EF (VoIP) and AF41 (video); unmarked bulk uses default class.
tc filter add dev "$DEV" protocol ip parent 1: prio 1 u32 \
    match ip tos 0xb8 0xfc flowid 1:10
tc filter add dev "$DEV" protocol ip parent 1: prio 1 u32 \
    match ip tos 0x88 0xfc flowid 1:20

echo "HTB scheduler configured on $DEV"

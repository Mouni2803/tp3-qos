#!/bin/sh
set -eu

DEV=g1-eth1

if [ "$#" -gt 1 ]; then
    echo "Usage: $0 [output-file]" >&2
    exit 2
fi

if [ "$#" -eq 1 ]; then
    tc -s class show dev "$DEV" > "$1"
    echo "Class counters saved to $1"
else
    tc -s class show dev "$DEV"
fi

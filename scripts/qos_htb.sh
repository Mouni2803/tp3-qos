#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

bash "$SCRIPT_DIR/classify_dscp.sh"
bash "$SCRIPT_DIR/firewall_allow_flows.sh"
bash "$SCRIPT_DIR/schedule_htb_dscp.sh"
bash "$SCRIPT_DIR/monitor_classes.sh"

#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

sudo mn -c
sudo python3 scripts/run_experiment.py \
  --condition baseline --runs 5 --duration 60

sudo mn -c
sudo python3 scripts/run_experiment.py \
  --condition qos \
  --qos-script ./scripts/qos_htb.sh \
  --runs 5 --duration 60

python3 scripts/plot_results.py

# Mininet QoS TP3

This project compares baseline traffic with HTB QoS on the 10 Mbit/s bottleneck link through virtual gateway `g1`.

## Traffic

- VoIP: UDP port 5201, 64 Kbit/s
- Video: UDP port 5202, 4 Mbit/s
- Bulk data: TCP port 5203

## QoS modules

The `scripts/qos_htb.sh` script sources these modules:

- `classify_dscp.sh` identifies flows by protocol and port and applies DSCP markings.
- `firewall_allow_flows.sh` configures access rules for the test traffic.
- `schedule_htb_dscp.sh` installs HTB classes on `g1-eth1`. Its filters match IP TOS/DSCP values: `0xb8` maps to class `1:10` and `0x88` maps to class `1:20`.
- `monitor_classes.sh` records HTB class counters.

## Reproduce the five-run comparison

Run from the repository root. The `all` scenario includes VoIP, video, and bulk TCP traffic.

```bash
sudo mn -c
sudo python3 scripts/run_experiment.py --condition baseline --scenario all --runs 5 --duration 30

sudo mn -c
sudo python3 scripts/run_experiment.py --condition qos --qos-script ./scripts/qos_htb.sh --scenario all --runs 5 --duration 30
## Realtime control

This short control runs VoIP and video without bulk TCP:

```bash
sudo mn -c
sudo python3 scripts/run_experiment.py --condition baseline --scenario realtime --runs 1 --duration 10

sudo mn -c
sudo python3 scripts/run_experiment.py --condition qos --qos-script ./scripts/qos_htb.sh --scenario realtime --runs 1 --duration 10
The results directory also contains five-run, 30-second realtime results.

## Results and plots

CSV files, iperf3 JSON files, and HTB class counters are stored under `results/`. Run this command to regenerate the current comparison plot:

```bash
sudo python3 scripts/plot_results.py

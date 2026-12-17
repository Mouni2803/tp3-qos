# Mininet QoS TP3

Software-based QoS in Mininet using DSCP classification, HTB scheduling, firewall access control, and monitoring.

**Author:** Mounika Gopi (pg64009@uminho.pt)  
**Course:** Qualidade de Serviço na Internet (QoSI), Universidade do Minho, 2026/27

**Project:** Individual

This project compares baseline traffic with HTB QoS on the 10 Mbit/s bottleneck link through virtual gateway `g1`.

## Topology

```text
h1 (VoIP)  -+                                  +- srv1: UDP 5201, 64 Kbit/s
h2 (Video) -+- s1 - g1 --(10 Mbit/s)-- s2 -----+- srv2: UDP 5202, 4 Mbit/s
h3 (Bulk)  -+                                  +- srv3: TCP 5203, greedy
```

## Traffic

- VoIP: UDP port 5201 at 64 Kbit/s
- Video: UDP port 5202 at 4 Mbit/s
- Bulk data: TCP port 5203

## QoS modules

The `scripts/qos_htb.sh` script runs these modules in order:

- `classify_dscp.sh` identifies flows by protocol and port, then marks VoIP as EF and video as AF41. Bulk traffic uses the default marking.
- `firewall_allow_flows.sh` configures access rules for the test traffic.
- `schedule_htb_dscp.sh` installs HTB classes on `g1-eth1`. Its filters match IP TOS/DSCP values: `0xb8` maps to class `1:10`, and `0x88` maps to class `1:20`.
- `monitor_classes.sh` records HTB class counters.

DSCP EF (`0x2e`) and AF41 (`0x22`) appear in the TOS byte as `0xb8` and `0x88`, respectively.

## Requirements

Ubuntu VM with Mininet, Open vSwitch, iperf3, iproute2 (`tc`), iptables, Python 3, matplotlib, and pandas. Run the experiment commands with `sudo`.

## Five-run comparison

Run these commands from the repository root. The `all` scenario includes VoIP, video, and bulk TCP traffic.

```bash
sudo mn -c
sudo python3 scripts/run_experiment.py --condition baseline --scenario all --runs 5 --duration 30

sudo mn -c
sudo python3 scripts/run_experiment.py --condition qos --qos-script ./scripts/qos_htb.sh --scenario all --runs 5 --duration 30
```

## Realtime control

The `realtime` scenario runs VoIP and video without bulk TCP. These five-run, 30-second results are also stored in `results/`.

```bash
sudo mn -c
sudo python3 scripts/run_experiment.py --condition baseline --scenario realtime --runs 5 --duration 30

sudo mn -c
sudo python3 scripts/run_experiment.py --condition qos --qos-script ./scripts/qos_htb.sh --scenario realtime --runs 5 --duration 30
```

## Results and plots

CSV files, iperf3 JSON files, and HTB class counters are stored under `results/`. Regenerate the comparison plot with:

```bash
python3 scripts/plot_results.py
```

The following values are the means from five 30-second runs of the `all` scenario, without netem impairment. Standard deviations are not included.

| Metric | Baseline | HTB QoS |
|---|---:|---:|
| VoIP jitter (ms) | 55.556 | 0.165 |
| VoIP loss (%) | 5.640 | 0 |
| Video jitter (ms) | 9.039 | 0.756 |
| Video loss (%) | 4.323 | 0 |
| Bulk TCP throughput (Mbit/s) | 5.170 | 4.390 |

In these runs, QoS improved the measured VoIP and video results while bulk TCP throughput was lower. Firewall evidence, including the allowed port 5201 test and blocked port 5999 test, is saved in [results/firewall_validation.txt](results/firewall_validation.txt).

## Limitations

The experiment runs inside a VM, so timings may differ from those on a physical network. All functions run on one gateway; they are not deployed as separate containerized VNFs. The experiments use one bottleneck rate with varying traffic loads. Loss can still occur under netem impairment or overload.


## Tuning observations

Single 60-second QoS runs. Historical bulk leaf settings were not recorded in these CSV files.

| Run | VoIP jitter ms | VoIP loss % | Video jitter ms | Video loss % | Bulk Mbit/s |
|---|---:|---:|---:|---:|---:|
| tuned4 | 0.044 | 0.000 | 1.381 | 2.413 | 3.616 |
| video4 | 0.406 | 5.100 | 3.699 | 0.816 | 4.663 |

Current HTB rates: VoIP 1, video 3, bulk 1 Mbit/s; all ceilings 10 Mbit/s. A saved configuration also used a 5 Mbit/s bulk ceiling. The exact historical configuration and leaf queue for each run could not be verified.


## Ping class validation

An isolated ping test sent 10 ICMP packets. The DSCP EF marking rule and HTB class `1:10` each counted 10 packets. All pings succeeded. See [validation evidence](results/ping_class_validation.txt).

## Final RTT, load sweep and netem

Each trial lasted 20 seconds with concurrent traffic and ping. Baseline ping used TOS 0; QoS ping used TOS 0xb8. Values are mean and sample SD across runs.

### RTT: five runs per condition

| Condition | RTT (ms) |
|---|---:|
| baseline | 843.821 ± 23.127 |
| qos | 0.157 ± 0.127 |

### Video load sweep

| Condition | Video Mbit/s | RTT ms | Video loss % |
|---|---:|---:|---:|
| baseline | 2 | 792.341 ± 43.252 | 9.934 ± 0.305 |
| baseline | 4 | 818.537 ± 7.417 | 7.380 ± 0.777 |
| baseline | 6 | 909.898 ± 8.750 | 5.838 ± 0.710 |
| baseline | 8 | 998.228 ± 24.993 | 5.662 ± 2.889 |
| qos | 2 | 0.118 ± 0.110 | 0.000 ± 0.000 |
| qos | 4 | 0.062 ± 0.009 | 0.000 ± 0.000 |
| qos | 6 | 0.063 ± 0.016 | 0.000 ± 0.000 |
| qos | 8 | 0.068 ± 0.008 | 0.000 ± 0.000 |

![RTT](results/final_sweep/rtt_ms_vs_load.png)

![Video loss](results/final_sweep/video_loss_pct_vs_load.png)

### Netem: three runs per condition

Client egress: 20 ms delay, 5 ms jitter and 1% loss.

| Condition | RTT ms | Video loss % | Bulk Mbit/s |
|---|---:|---:|---:|
| baseline | 39.551 ± 1.852 | 0.912 ± 0.015 | 5.219 ± 0.084 |
| qos | 20.281 ± 0.219 | 1.028 ± 0.104 | 5.116 ± 0.177 |

## Results and report mapping

| Location | Report section | Contents |
|---|---|---|
| `results/*_5runs_30s*.csv` | 6.1 | Main 30 s comparison |
| `results/*_5runs_60s*.csv` | 6.1-6.2 | Extended comparison and loss analysis |
| `results/final_rtt/` | 6.3 | RTT measurements |
| `results/final_sweep/` | 6.4 | Video load sweep and plots |
| `results/final_netem/` | 6.5 | Repeated netem measurements |
| `results/*_5runs_30s_realtime.csv` | 6.6 | Realtime control |
| `results/tuned4_qos_1runs_60s.csv`, `results/video4_qos_1runs_60s.csv` | 6.7 | Historical tuning |
| `results/firewall_validation.txt` | Appendix A | Firewall validation |
| `results/ping_class_validation.txt` | 4.3 | Classification validation |
| `archive/` | Historical work | Earlier scripts and results |

The historical `results/qos_1runs_60s.csv` contains three separate
single-run experiments appended to the same file. It should not be
treated as a controlled three-run comparison.

## Regenerating the figures and tables

The figures and summary tables used in the report are produced from the saved CSV and class-counter files (no `sudo` needed):

```bash
python3 scripts/make_report_figures.py
```

It writes the PNG figures and `summary_tables.md` to `results/figures/`. The older script `scripts/plot_results.py` only draws the 60-second comparison plot (`results/baseline_vs_qos_60s.png`), and the load-sweep plots are also stored in `results/final_sweep/`.

## Final tests (RTT, load sweep, netem)

Each command creates a new `results/final_*` directory and refuses to overwrite an existing one, so move the old directory first.

```bash
sudo mn -c
sudo python3 scripts/run_pending_tests.py rtt      # or: sweep, netem
```

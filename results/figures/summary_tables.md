### Main comparison, 30s, n=5
| Metric | Baseline | HTB QoS |
|---|---|---|
| Voice jitter (ms) | 55.556 ± 2.599 | 0.165 ± 0.093 |
| Voice loss (%) | 5.640 ± 1.330 | 0.000 ± 0.000 |
| Video jitter (ms) | 9.039 ± 0.516 | 0.756 ± 0.108 |
| Video loss (%) | 4.323 ± 0.933 | 0.000 ± 0.000 |
| Video delivered throughput (Mbit/s) | 3.826 ± 0.038 | 4.000 ± 0.000 |
| Bulk TCP (Mbit/s) | 5.170 ± 0.103 | 4.390 ± 0.367 |
| Bulk TCP retransmissions | 360.2 ± 81.8 | 1081.4 ± 12.2 |

### Main comparison, 60s, n=5
| Metric | Baseline | HTB QoS |
|---|---|---|
| Voice jitter (ms) | 62.575 ± 15.266 | 0.056 ± 0.022 |
| Voice loss (%) | 5.920 ± 1.201 | 3.067 ± 4.575 |
| Video jitter (ms) | 9.167 ± 0.456 | 2.450 ± 1.728 |
| Video loss (%) | 4.020 ± 0.513 | 3.447 ± 5.054 |
| Video delivered throughput (Mbit/s) | 3.839 ± 0.021 | 3.861 ± 0.202 |
| Bulk TCP (Mbit/s) | 5.379 ± 0.140 | 5.117 ± 0.265 |
| Bulk TCP retransmissions | 256.8 ± 119.9 | 1835.2 ± 445.8 |

### Per-run class drops (60 s QoS)
| Class | run 1 | run 2 | run 3 | run 4 | run 5 |
|---|---|---|---|---|---|
| 1:1 | 0 | 0 | 0 | 0 | 0 |
| 1:10 | 0 | 0 | 0 | 0 | 0 |
| 1:20 | 0 | 0 | 0 | 0 | 0 |
| 1:30 | 1186 | 951 | 846 | 1351 | 1268 |

### Sweep (n=3)
| Video Mbit/s | Cond | RTT ms | Video loss % | Video jitter ms | Bulk Mbit/s |
|---|---|---|---|---|---|
| 2 | Baseline | 792.341 ± 43.252 | 9.934 ± 0.305 | 20.18 ± 14.65 | 5.81 ± 0.35 |
| 2 | HTB QoS | 0.118 ± 0.110 | 0.000 ± 0.000 | 1.34 ± 0.05 | 5.36 ± 0.19 |
| 4 | Baseline | 818.537 ± 7.417 | 7.380 ± 0.777 | 8.33 ± 2.19 | 4.83 ± 0.43 |
| 4 | HTB QoS | 0.062 ± 0.009 | 0.000 ± 0.000 | 1.79 ± 1.73 | 4.28 ± 0.02 |
| 6 | Baseline | 909.898 ± 8.750 | 5.838 ± 0.710 | 7.41 ± 0.37 | 3.56 ± 0.02 |
| 6 | HTB QoS | 0.063 ± 0.016 | 0.000 ± 0.000 | 4.07 ± 0.86 | 3.19 ± 0.02 |
| 8 | Baseline | 998.228 ± 24.993 | 5.662 ± 2.889 | 6.60 ± 0.38 | 1.61 ± 0.64 |
| 8 | HTB QoS | 0.068 ± 0.008 | 0.000 ± 0.000 | 3.53 ± 2.88 | 1.74 ± 0.00 |

### Realtime control (voice + video, no bulk), 30 s
| Metric | Baseline | HTB QoS |
|---|---|---|
| Voice jitter (ms) | 0.0272 ± 0.0228 | 0.0189 ± 0.0148 |
| Voice loss (%) | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 |
| Video jitter (ms) | 0.0157 ± 0.0093 | 0.0198 ± 0.0198 |
| Video loss (%) | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 |
(n = 5 runs per condition)
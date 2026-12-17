#!/usr/bin/env python3
"""Regenerate every figure and summary table used in the final report.

Reads only the CSV / class-counter files in results/ and writes to results/figures/.
Run from the repository root (no sudo needed):   python3 scripts/make_report_figures.py
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
OUT = RES / "figures"
OUT.mkdir(exist_ok=True)

BASE, QOS = "#2B65A6", "#0E8A8A"
LABEL = {"baseline": "Baseline", "qos": "HTB QoS"}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})


def ms(series):
    s = pd.to_numeric(series, errors="coerce").dropna()
    return s.mean(), (s.std(ddof=1) if len(s) > 1 else 0.0)


def shared_legend(fig, ax):
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, loc="upper right", ncol=2, frameon=False, bbox_to_anchor=(0.99, 1.0))


def bars(ax, groups, data, ylabel, log=False, fmt="%.3g"):
    """data[cond] = list of (mean, sd) per group."""
    x = np.arange(len(groups))
    w = 0.36
    top = 0
    for i, cond in enumerate(("baseline", "qos")):
        m = [d[0] for d in data[cond]]
        s = [d[1] for d in data[cond]]
        ax.bar(x + (i - 0.5) * w, m, w, yerr=s, capsize=3,
               color=BASE if cond == "baseline" else QOS, label=LABEL[cond],
               error_kw={"elinewidth": 0.8})
        for xi, mi, si in zip(x + (i - 0.5) * w, m, s):
            ax.annotate(fmt % mi, (xi, mi + si), ha="center", va="bottom",
                        fontsize=7.5, xytext=(0, 2), textcoords="offset points")
        top = max(top, max(a + b for a, b in zip(m, s)))
    ax.set_xticks(x)
    ax.set_xticklabels(groups)
    ax.set_ylabel(ylabel)
    if log:
        ax.set_yscale("log")
        ax.set_ylim(top=top * 6)
    else:
        ax.set_ylim(0, top * 1.18 if top else 1)
    ax.grid(axis="y", alpha=0.25)


# ---------------------------------------------------------------- main 30/60 s
main = {}
for dur in ("30s", "60s"):
    for cond in ("baseline", "qos"):
        df = pd.read_csv(RES / f"{cond}_5runs_{dur}.csv")
        # iperf3 (3.7) reports only the SENDING rate for UDP: delivered = sent x (1 - loss)
        loss = pd.to_numeric(df.loss_pct, errors="coerce").fillna(0)
        df["delivered_mbps"] = df.throughput_mbps * (1 - loss / 100)
        main[(dur, cond)] = df


def stat(dur, cond, flow, col):
    d = main[(dur, cond)]
    return ms(d[d.flow == flow][col])


fig, axes = plt.subplots(1, 4, figsize=(11, 3.2))
panels = [("voip", "jitter_ms", "Voice jitter (ms, log)", True),
          ("voip", "loss_pct", "Voice loss (%)", False),
          ("video", "jitter_ms", "Video jitter (ms, log)", True),
          ("video", "loss_pct", "Video loss (%)", False)]
for ax, (flow, col, yl, log) in zip(axes, panels):
    bars(ax, ["30 s", "60 s"],
         {c: [stat(d, c, flow, col) for d in ("30s", "60s")] for c in ("baseline", "qos")},
         yl, log=log, fmt="%.3g")
fig.suptitle("Five runs per condition and duration, mean \u00b1 sample SD", fontsize=10, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.93))
shared_legend(fig, axes[0])
fig.savefig(OUT / "fig_main_udp.png", dpi=200)
plt.close(fig)

# bulk throughput + retransmissions
fig, axes = plt.subplots(1, 2, figsize=(7, 3.2))
bars(axes[0], ["30 s", "60 s"],
     {c: [stat(d, c, "bulk_tcp", "throughput_mbps") for d in ("30s", "60s")] for c in ("baseline", "qos")},
     "Bulk TCP throughput (Mbit/s)", fmt="%.2f")
bars(axes[1], ["30 s", "60 s"],
     {c: [stat(d, c, "bulk_tcp", "tcp_retransmits") for d in ("30s", "60s")] for c in ("baseline", "qos")},
     "TCP retransmissions per run", fmt="%.0f")
fig.tight_layout(rect=(0, 0, 1, 0.92))
shared_legend(fig, axes[0])
fig.savefig(OUT / "fig_bulk_tradeoff.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- RTT
rtt = pd.read_csv(RES / "final_rtt" / "runs.csv")
fig, ax = plt.subplots(figsize=(4.6, 3.2))
vals = {c: ms(rtt[rtt.condition == c].rtt_ms) for c in ("baseline", "qos")}
bars(ax, ["Ping RTT under load"], {c: [vals[c]] for c in vals}, "RTT (ms, log scale)", log=True, fmt="%.3f")
ax.legend(frameon=False, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "fig_rtt.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- sweep
sw = pd.read_csv(RES / "final_sweep" / "runs.csv")
rates = sorted(sw.video_mbps.unique())
fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
for ax, (col, yl, log) in zip(axes, [("rtt_ms", "Ping RTT (ms, log)", True),
                                      ("video_loss_pct", "Video loss (%)", False),
                                      ("bulk_mbps", "Bulk TCP throughput (Mbit/s)", False)]):
    for cond, style, colr in (("baseline", "o--", BASE), ("qos", "s-", QOS)):
        g = sw[sw.condition == cond].groupby("video_mbps")[col]
        m, s = g.mean().reindex(rates), g.std(ddof=1).reindex(rates).fillna(0)
        ax.errorbar(rates, m, yerr=s, fmt=style, color=colr, capsize=3, label=LABEL[cond])
    ax.set_xlabel("Offered video rate (Mbit/s)")
    ax.set_ylabel(yl)
    ax.set_xticks(rates)
    if log:
        ax.set_yscale("log")
    else:
        ax.set_ylim(bottom=0)
    ax.grid(alpha=0.25)
axes[0].legend(frameon=False, loc="center right")
fig.suptitle("Video-rate sweep, three 20 s runs per point, mean \u00b1 sample SD", fontsize=10, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(OUT / "fig_sweep.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- netem
ne = pd.read_csv(RES / "final_netem" / "runs.csv")
fig, axes = plt.subplots(1, 4, figsize=(11, 3.0))
for ax, (col, yl, f) in zip(axes, [("rtt_ms", "Ping RTT (ms)", "%.1f"), ("video_loss_pct", "Video loss (%)", "%.2f"),
                                   ("video_jitter_ms", "Video jitter (ms)", "%.2f"), ("bulk_mbps", "Bulk TCP (Mbit/s)", "%.2f")]):
    bars(ax, ["netem"], {c: [ms(ne[ne.condition == c][col])] for c in ("baseline", "qos")}, yl, fmt=f)
fig.suptitle("netem 20 ms \u00b1 5 ms delay and 1% loss on client egress, three 20 s runs", fontsize=10, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.92))
shared_legend(fig, axes[0])
fig.savefig(OUT / "fig_netem.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- loss localisation (60 s QoS)
q60 = main[("60s", "qos")]
runs = sorted(q60.run.unique())
cum = {}
for r in runs:
    txt = (RES / f"qos_5runs_60s_run_{r:02d}_classes.txt").read_bytes().decode("utf-8", "replace")
    for m in re.finditer(r"class htb (1:\d+)[^\n]*\n Sent \d+ bytes \d+ pkt \(dropped (\d+),", txt):
        cum.setdefault(m.group(1), {})[r] = int(m.group(2))
per_run = {k: [v[r] - (v[r - 1] if r > 1 else 0) for r in runs] for k, v in cum.items()}

fig, axes = plt.subplots(1, 2, figsize=(9, 3.2))
x = np.arange(len(runs))
axes[0].bar(x - 0.2, [q60[(q60.run == r) & (q60.flow == "voip")].loss_pct.iloc[0] for r in runs], 0.4, color=BASE, label="Voice loss")
axes[0].bar(x + 0.2, [q60[(q60.run == r) & (q60.flow == "video")].loss_pct.iloc[0] for r in runs], 0.4, color=QOS, label="Video loss")
axes[0].set_xticks(x)
axes[0].set_xticklabels([f"run {r}" for r in runs])
axes[0].set_ylabel("UDP loss reported by iperf3 (%)")
axes[0].set_title("QoS, 60 s: loss only in runs 4 and 5", fontsize=9)
axes[0].legend(frameon=False)
w = 0.26
for i, (cid, nm, colr) in enumerate((("1:10", "1:10 voice", BASE), ("1:20", "1:20 video", QOS), ("1:30", "1:30 bulk", "#C26A1B"))):
    axes[1].bar(x + (i - 1) * w, per_run.get(cid, [0] * len(runs)), w, color=colr, label=nm)
axes[1].set_xticks(x)
axes[1].set_xticklabels([f"run {r}" for r in runs])
axes[1].set_ylabel("Packets dropped in the HTB class (per run)")
axes[1].set_title("Class drops: none in voice/video classes", fontsize=9)
axes[1].legend(frameon=False)
for ax in axes:
    ax.grid(axis="y", alpha=0.25)
fig.tight_layout()
fig.savefig(OUT / "fig_loss_localisation.png", dpi=200)
plt.close(fig)

# ---------------------------------------------------------------- summary tables (markdown)
lines = []


def row(label, a, b, f="%.3f"):
    return "| %s | %s \u00b1 %s | %s \u00b1 %s |" % (label, f % a[0], f % a[1], f % b[0], f % b[1])


for dur in ("30s", "60s"):
    lines += [f"### Main comparison, {dur}, n=5", "| Metric | Baseline | HTB QoS |", "|---|---|---|"]
    for flow, col, lab in [("voip", "jitter_ms", "Voice jitter (ms)"), ("voip", "loss_pct", "Voice loss (%)"),
                           ("video", "jitter_ms", "Video jitter (ms)"), ("video", "loss_pct", "Video loss (%)"),
                           ("video", "delivered_mbps", "Video delivered throughput (Mbit/s)"),
                           ("bulk_tcp", "throughput_mbps", "Bulk TCP (Mbit/s)"),
                           ("bulk_tcp", "tcp_retransmits", "Bulk TCP retransmissions")]:
        lines.append(row(lab, stat(dur, "baseline", flow, col), stat(dur, "qos", flow, col), "%.3f" if "retr" not in col else "%.1f"))
    lines.append("")

lines += ["### Per-run class drops (60 s QoS)", "| Class | " + " | ".join(f"run {r}" for r in runs) + " |",
          "|---|" + "---|" * len(runs)]
for cid in sorted(per_run):
    lines.append(f"| {cid} | " + " | ".join(str(v) for v in per_run[cid]) + " |")
lines.append("")

lines += ["### Sweep (n=3)", "| Video Mbit/s | Cond | RTT ms | Video loss % | Video jitter ms | Bulk Mbit/s |", "|---|---|---|---|---|---|"]
for rate in rates:
    for cond in ("baseline", "qos"):
        d = sw[(sw.video_mbps == rate) & (sw.condition == cond)]
        lines.append("| %g | %s | %.3f \u00b1 %.3f | %.3f \u00b1 %.3f | %.2f \u00b1 %.2f | %.2f \u00b1 %.2f |" % (
            (rate, LABEL[cond]) + ms(d.rtt_ms) + ms(d.video_loss_pct) + ms(d.video_jitter_ms) + ms(d.bulk_mbps)))
lines.append("")

rt = {}
for dur_label, fn in (("30 s", "5runs_30s_realtime"),):
    for cond in ("baseline", "qos"):
        p = RES / f"{cond}_{fn}.csv"
        if p.exists():
            rt[cond] = pd.read_csv(p)
if len(rt) == 2:
    lines += ["### Realtime control (voice + video, no bulk), 30 s", "| Metric | Baseline | HTB QoS |", "|---|---|---|"]
    for flow, col, lab in [("voip", "jitter_ms", "Voice jitter (ms)"), ("voip", "loss_pct", "Voice loss (%)"),
                           ("video", "jitter_ms", "Video jitter (ms)"), ("video", "loss_pct", "Video loss (%)")]:
        a = ms(rt["baseline"][rt["baseline"].flow == flow][col])
        b = ms(rt["qos"][rt["qos"].flow == flow][col])
        lines.append(row(lab, a, b, "%.4f"))
    lines.append(f"(n = {rt['baseline'].run.nunique()} runs per condition)")

(OUT / "summary_tables.md").write_text("\n".join(lines), encoding="utf-8")
print("Wrote figures and summary_tables.md to", OUT)

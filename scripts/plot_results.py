from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

results = Path(__file__).resolve().parent.parent / "results"

for duration in [30, 60]:
    files = [
        results / f"baseline_5runs_{duration}s.csv",
        results / f"qos_5runs_{duration}s.csv",
    ]
    data = pd.concat([pd.read_csv(p) for p in files])
    means = data.groupby(["flow", "condition"]).mean(numeric_only=True)

    metrics = [
        ("throughput_mbps", "Throughput (Mbit/s)", ["voip", "video", "bulk_tcp"]),
        ("jitter_ms", "Jitter (ms)", ["voip", "video"]),
        ("loss_pct", "Packet loss (%)", ["voip", "video"]),
        ("tcp_retransmits", "TCP retransmissions", ["bulk_tcp"]),
    ]

    fig, axes = plt.subplots(2, 2, figsize=(11, 8))
    for ax, (metric, title, flows) in zip(axes.flat, metrics):
        values = means[metric].unstack("condition").reindex(flows)
        values[["baseline", "qos"]].plot(kind="bar", ax=ax, rot=0)
        ax.set_title(title)
        ax.set_xlabel("")
        ax.grid(axis="y", alpha=0.3)

    fig.suptitle(f"Baseline vs QoS: five {duration}s runs")
    fig.tight_layout()
    suffix = "" if duration == 30 else "_60s"
    fig.savefig(results / f"baseline_vs_qos{suffix}.png", dpi=180)
    plt.close(fig)

sweep = results / "final_sweep"
data = pd.read_csv(sweep / "runs.csv")

for metric, label in [
    ("rtt_ms", "Mean RTT (ms)"),
    ("video_loss_pct", "Video loss (%)"),
]:
    fig, ax = plt.subplots(figsize=(8, 5))
    for condition in ["baseline", "qos"]:
        group = data[data["condition"] == condition]
        means = group.groupby("video_mbps")[metric].mean().sort_index()
        ax.plot(means.index, means.values, marker="o", label=condition)

    ax.set_xlabel("Video offered load (Mbit/s)")
    ax.set_ylabel(label)
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(sweep / f"{metric}_vs_load.png", dpi=160)
    plt.close(fig)

print("All comparison and sweep plots regenerated.")

import argparse
import csv
import json
import re
import statistics
import subprocess
import time
from pathlib import Path
from contextlib import ExitStack

from mininet.net import Mininet
from mininet.node import OVSBridge
from mininet.link import TCLink
from mininet.log import setLogLevel
from topo_g1 import G1Topo

p = argparse.ArgumentParser()
p.add_argument("test", choices=["rtt", "sweep", "netem"])
args = p.parse_args()

root = Path(__file__).resolve().parent.parent
out = root / "results" / ("final_" + args.test)
out.mkdir(parents=True, exist_ok=False)

net = Mininet(topo=G1Topo(bottleneck=True),
              switch=OVSBridge, link=TCLink, controller=None)
servers = []
rows = []
duration = 20

try:
    net.start()
    g = net.get("g1")
    for cmd in [
        "ip addr flush dev g1-eth0",
        "ip addr flush dev g1-eth1",
        "ip addr add 10.0.4.1/24 dev g1-eth0",
        "ip addr add 10.0.5.1/24 dev g1-eth1",
        "sysctl -w net.ipv4.ip_forward=1"
    ]:
        g.cmd(cmd)

    for h in ["h1", "h2", "h3"]:
        net.get(h).cmd("ip route replace default via 10.0.4.1")
    for h in ["srv1", "srv2", "srv3"]:
        net.get(h).cmd("ip route replace default via 10.0.5.1")

    for h, port in [("srv1", 5201), ("srv2", 5202), ("srv3", 5203)]:
        servers.append(net.get(h).popen(
            ["iperf3", "-s", "-p", str(port)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    time.sleep(1)

    for condition in ["baseline", "qos"]:
        if condition == "qos":
            result = g.popen(
                ["bash", str(root / "scripts/qos_htb.sh")],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            output, _ = result.communicate()
            print(output.decode(), flush=True)
            if result.returncode:
                raise RuntimeError("QoS setup failed")

        (out / (condition + "_qdisc.txt")).write_text(
            g.cmd("tc qdisc show dev g1-eth1"))

        rates = [2, 4, 6, 8] if args.test == "sweep" else [4]
        repeats = 5 if args.test == "rtt" else 3

        if args.test == "netem":
            for h in ["h1", "h2", "h3"]:
                msg = net.get(h).cmd(
                    "tc qdisc replace dev " + h +
                    "-eth0 root netem delay 20ms 5ms loss 1% 2>&1")
                if msg.strip():
                    raise RuntimeError(msg)

        for rate in rates:
            for run in range(1, repeats + 1):
                stem = f"{condition}_video{rate}_run{run:02d}"
                print("Running", stem, flush=True)

                for attempt in range(3):
                    with ExitStack() as stack:
                        jobs = []
                        files = {}
                        specs = [
                            ("voip", "h1", "10.0.5.21", "5201",
                             ["-u", "-b", "64K", "-l", "160"]),
                            ("video", "h2", "10.0.5.22", "5202",
                             ["-u", "-b", f"{rate}M"]),
                            ("bulk", "h3", "10.0.5.23", "5203", [])
                        ]
                        for flow, host, ip, port, opts in specs:
                            path = out / (stem + "_" + flow + ".json")
                            files[flow] = path
                            f = stack.enter_context(path.open("w"))
                            cmd = ["iperf3", "-J", "-c", ip, "-p", port,
                                   "-t", str(duration)] + opts
                            jobs.append(net.get(host).popen(
                                cmd, stdout=f, stderr=subprocess.STDOUT))

                        pingfile = out / (stem + "_ping.txt")
                        f = stack.enter_context(pingfile.open("w"))
                        tos = "0xb8" if condition == "qos" else "0"
                        jobs.append(net.get("h1").popen(
                            ["ping", "-n", "-Q", tos, "-i", "0.2",
                             "-w", str(duration), "10.0.5.21"],
                            stdout=f, stderr=subprocess.STDOUT))

                        codes = [job.wait() for job in jobs]
                        if any(codes[:3]):
                            if attempt == 2:
                                raise RuntimeError("iperf failed: " + stem)
                            print("Retrying", stem, flush=True)
                            time.sleep(2)
                            continue

                    break

                ping = pingfile.read_text()
                m = re.search(r"= ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+) ms", ping)
                if not m:
                    raise RuntimeError("Ping failed: " + stem)

                video = json.loads(files["video"].read_text())["end"]
                v = video.get("sum_received") or video.get("sum", {})
                bulk = json.loads(files["bulk"].read_text())["end"]
                row = {
                    "condition": condition, "video_mbps": rate,
                    "run": run, "rtt_ms": float(m.group(2)),
                    "video_loss_pct": v.get("lost_percent", ""),
                    "video_jitter_ms": v.get("jitter_ms", ""),
                    "bulk_mbps": bulk["sum_received"]["bits_per_second"] / 1e6
                }
                rows.append(row)

                if condition == "qos":
                    (out / (stem + "_classes.txt")).write_text(
                        g.cmd("tc -s class show dev g1-eth1") +
                        "\n" + g.cmd("tc filter show dev g1-eth1 parent 1:"))

                with (out / "runs.csv").open("w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=rows[0].keys())
                    w.writeheader()
                    w.writerows(rows)

finally:
    for s in servers:
        s.terminate()
    net.stop()

summary = []
for condition in ["baseline", "qos"]:
    for rate in rates:
        group = [r for r in rows if r["condition"] == condition
                 and r["video_mbps"] == rate]
        vals = [r["rtt_ms"] for r in group]
        summary.append({
            "condition": condition, "video_mbps": rate,
            "rtt_mean_ms": statistics.mean(vals),
            "rtt_sd_ms": statistics.stdev(vals)
        })

with (out / "rtt_summary.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=summary[0].keys())
    w.writeheader()
    w.writerows(summary)

if args.test == "sweep":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    for metric, label in [
        ("rtt_ms", "Mean RTT (ms)"),
        ("video_loss_pct", "Video loss (%)")
    ]:
        for condition in ["baseline", "qos"]:
            means = [
                statistics.mean(float(r[metric]) for r in rows
                    if r["condition"] == condition
                    and r["video_mbps"] == rate)
                for rate in rates
            ]
            plt.plot(rates, means, marker="o", label=condition)
        plt.xlabel("Video offered load (Mbit/s)")
        plt.ylabel(label)
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(out / (metric + "_vs_load.png"), dpi=160)
        plt.close()

print("Results saved:", out)

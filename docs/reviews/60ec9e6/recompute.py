"""Offline RMSE from the archived synthetic data. No vehicle or network access."""
import csv
import math
from pathlib import Path

source = Path(__file__).resolve().parents[2] / "16207-research" / "spikes.csv"
with source.open(encoding="utf-8-sig", newline="") as handle:
    rows = [r for r in csv.DictReader(handle) if r["valid"] == "1"]

print("window n raw ema kf robust (m/s)")
for name, lo, hi, closed in [
    ("all", 0, math.inf, False),
    ("bias", 5.3, 5.5, False),
    ("recovery", 5.5, 5.7, False),
    ("including_endpoint", 5.5, 5.7, True),
]:
    segment = []
    for row in rows:
        t = float(row["t_s"])
        if lo <= t and (t < hi or (closed and t == hi)):
            segment.append(row)
    scores = []
    for method in ("raw", "ema", "kf", "robust"):
        sq = [(float(r[method]) - float(r["ref_mps"])) ** 2 for r in segment]
        scores.append(f"{math.sqrt(sum(sq) / len(sq)):.4f}")
    print(name, len(segment), *scores)

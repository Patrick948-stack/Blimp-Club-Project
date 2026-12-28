"""Sweep one setting of the one-balloon flight and draw the contact rate.

python sim/practice_sweep.py net_buoyancy_g -10 -5 0 5          (grams of extra lift)
python sim/practice_sweep.py gust 0 0.1 0.2 0.3                 (m/s)
python sim/practice_sweep.py mismatch 0 0.1 0.2                 (left/right motor difference)
python sim/practice_sweep.py drop_prob 0 0.2 0.4                (share of lost camera frames)
"""
import argparse, csv
from multiprocessing import Pool
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import blimp_sim as B, run_batch as Q


def one(job):
    p, v, s, c = job; r = B.run({**Q.ONE, "controller": c, "seed": s, "yaw_offset": [0, 5, -5][s % 3], p: v})[0]
    return {p: v, "seed": s, "controller": c, "contact": int(r["first_contact_s"] is not None), "contact_before_turn": int(r["contact_before_turn"]), "first_contact_s": r["first_contact_s"], "max_height_m": r["max_height_m"]}


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("setting", choices=["net_buoyancy_g", "gust", "mismatch", "drop_prob", "trim_cg_x_mm", "balloon_dz", "tmax_N"]); a.add_argument("values", nargs="+", type=float)
    a.add_argument("--seeds", type=int, default=6); a.add_argument("--first-seed", type=int, default=101, help="101 and up were never used for tuning"); a.add_argument("--controller", default="proposed")
    a = a.parse_args(); jobs = [(a.setting, v, a.first_seed + s, a.controller) for v in a.values for s in range(a.seeds)]
    with Pool(4) as p: rows = p.map(one, jobs)
    out = Path(f"My_{a.setting}_sweep"); w = csv.DictWriter(out.with_suffix(".csv").open("w", newline=""), rows[0]); w.writeheader(); w.writerows(rows)
    rate = [100 * sum(r["contact_before_turn"] for r in rows if r[a.setting] == v) / a.seeds for v in a.values]
    fig, ax = plt.subplots(figsize=(7, 4)); ax.plot(a.values, rate, "o-", color="#222"); ax.set(xlabel=a.setting, ylabel="Contact before turning (%)", ylim=(-5, 105), title=f"{a.controller}, {a.seeds} seeds per point"); ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(out.with_suffix(".png"), dpi=150)
    for v, r in zip(a.values, rate): print(f"{a.setting} = {v:g}: {r:.0f}%")
    print("Wrote", out.with_suffix(".csv"), "and", out.with_suffix(".png"))

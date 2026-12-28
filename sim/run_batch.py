"""Run a named suite in parallel and log every trial. python run_batch.py <suite> [--procs 8]"""
import argparse, csv, json
from multiprocessing import Pool
from pathlib import Path
import blimp_sim as B
ONE = dict(balloons=[(3.5, 0)], order=[0], start=(0, 0), heading=0.0, t_max=25.0, stop_after_first=True)
RECT = dict(t_max=120.0)
FIG8 = dict(t_max=120.0, order=[0, 2, 3, 1, 0], start=(-0.447, 0.894), heading=-63.4)
fig = lambda c: c.replace("proposed", "proposed_fig8") if c.startswith("proposed") else c


def suite(name):
    J = []
    if name == "mine":  # your own controller next to the current and proposed ones, 27 flights each
        return [j for c in ("delivered", "proposed", "mine") for j in [(l, {**o, "controller": c}) for l, o in suite("single") if o["controller"] == "proposed"]]
    if name == "single":
        for c in ("delivered", "pitch_fix_only", "no_commit", "proposed"):
            for z in (-.1, 0, .1):
                for y in (-10, 0, 10):
                    for s in (1, 2, 3): J.append((f"z{z:+.1f}_yaw{y:+d}", {**ONE, "controller": c, "z_offset": -z, "yaw_offset": y, "seed": s}))
    if name == "course":
        for c in ("delivered", "pitch_fix_only", "no_commit", "proposed"):
            for s in range(1, 6):
                J.append(("rectangle", {**RECT, "controller": c, "seed": s, "yaw_offset": [0, 3, -3, 6, -6][s - 1]}))
                J.append(("figure8", {**FIG8, "controller": fig(c), "seed": s, "yaw_offset": [0, 3, -3, 6, -6][s - 1]}))
    if name == "robust":
        V = {"nominal": {}, "mismatch+10%": dict(mismatch=.1), "mismatch-10%": dict(mismatch=-.1), "net+5g": dict(net_buoyancy_g=5), "net-5g": dict(net_buoyancy_g=-5),
             "net+10g": dict(net_buoyancy_g=10), "net-10g": dict(net_buoyancy_g=-10), "thrust_60%": dict(tmax_N=.147), "quadratic_pwm": dict(thrust_law="quadratic"),
             "cg_x+10mm": dict(trim_cg_x_mm=10), "cg_x-10mm": dict(trim_cg_x_mm=-10), "gust_0.1": dict(gust=.1), "gust_0.2": dict(gust=.2),
             "dropout_10%": dict(drop_prob=.1), "blackout_1-3s": dict(blackout=(1, 3)), "10Hz_loop": dict(control_hz=10), "latency_150ms": dict(latency_frames=3),
             "balloon_low_0.2m": dict(balloon_dz=-.2), "balloon_high_0.2m": dict(balloon_dz=.2)}
        for n, v in V.items():
            for s in (1, 2, 3): J.append((n, {**ONE, "controller": "proposed", "seed": s, "yaw_offset": [0, 5, -5][s - 1], **v}))
    return J


def go(job):
    label, over = job
    r, ev, turns = B.run(over)[:3]
    cfg = {**B.BASE, **over}
    return {"label": label, "controller": cfg["controller"], "seed": cfg["seed"], "z_offset_of_balloon_m": -cfg["z_offset"], "yaw_offset_deg": cfg["yaw_offset"], **r,
            "contact_events": ";".join(f"{e['t']}:b{e['balloon']}{'*' if e['ordered'] else ''}" for e in ev[:30]), "turn_events": ";".join(str(t["t"]) for t in turns[:15]),
            "config": json.dumps(over)}


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("suite"); a.add_argument("--procs", type=int, default=8); a = a.parse_args()
    with Pool(a.procs) as p: rows = p.map(go, suite(a.suite), chunksize=1)
    out = Path(__file__).parent / "results"; out.mkdir(exist_ok=True)
    with open(out / f"{a.suite}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
    key = "label" if a.suite == "robust" else "controller"
    for k in dict.fromkeys((r[key], r["label"] if a.suite == "course" else "") for r in rows):
        q = [r for r in rows if r[key] == k[0] and (a.suite != "course" or r["label"] == k[1])]
        print(f"{k[0]:18s}{k[1]:10s} n={len(q)} contact={sum(r['first_contact_s'] is not None for r in q)} contact_before_turn={sum(r['contact_before_turn'] for r in q)} "
              f"complete={sum(r['completed'] for r in q)} ordered={[r['ordered_completed'] for r in q][:9]} lap={[r['lap_s'] for r in q][:5]} exit={[r['left_arena_s'] for r in q][:5]} "
              f"zmax={max(r['max_height_m'] for r in q)} guard_s={sum(r['tether_touch_guard_s'] for r in q):.2f} disk_s={sum(r['tether_in_rotor_disk_s'] for r in q):.2f}")

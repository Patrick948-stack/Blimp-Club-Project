"""Coarse gain sweep for the firmware proposal. Compiles one library per setting."""
import itertools, subprocess, sys, json
from multiprocessing import Pool
import blimp_sim as B, run_batch as Q
def build(a):
    n, fl = a
    s = open("build_controllers.sh").read().split("one delivered")[0] + f"one {n} ../firmware_proposal -DV_DIV=MAX_H {fl}\n"
    open(f"build/{n}.sh", "w").write(s.replace('cd "$(dirname "$0")"', 'cd "$(dirname "$0")/.."')); subprocess.run(["sh", f"build/{n}.sh"], check=True)
def job(a): return a[0], a[1], B.run(a[2])[0]
if __name__ == "__main__":
    G = [(f"t{i}", f"-DKD_VALUE=100 -DFWD_VALUE={fw} -DTKD_VALUE={tk} -DTURN_CAP_VALUE={cap} -DDB_VALUE={db} -DCOMMIT_MS_VALUE={cm}")
         for i, (fw, tk, cap, db, cm) in enumerate(itertools.product((20, 30, 40), (40, 90), (120, 215), (.08, .31), (1500, 2500)))]
    J = []
    with Pool(9) as p:
        p.map(build, G)
        for n, _ in G:
            J += [(n, "one", {**Q.ONE, "controller": n, "yaw_offset": y, "z_offset": z, "seed": 1}) for y in (-10, 0, 10) for z in (-.1, .1)]
            J += [(n, "rect", {**Q.RECT, "controller": n, "yaw_offset": y, "seed": 1}) for y in (0, 4, -4)]
        R = p.map(job, J, chunksize=2)
    T = []
    for n, f in G:
        o = [r for a, k, r in R if a == n and k == "one"]; c = [r for a, k, r in R if a == n and k == "rect"]
        T.append((sum(r["contact_before_turn"] for r in o), sum(r["ordered_completed"] for r in c), f, [(r["ordered_completed"], r["left_arena_s"], r["lap_s"]) for r in c]))
    for t in sorted(T, key=lambda t: (-t[1], -t[0]))[:14]: print(t)

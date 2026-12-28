"""Path plots, rendered contact frame and structural/clearance comparison."""
import csv, json, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, numpy as np, mujoco
import blimp_sim as B, run_batch as Q
H = Path(__file__).parent; R = H / "results"; C1, C2, G = "#b4532a", "#1f6f8b", "#5b6b73"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
for c, col, lab in (("delivered", C1, "Firmware as delivered"), ("proposed", C2, "Rev D firmware proposal")):
    r, e, t, tr, x = B.run({**Q.ONE, "controller": c, "seed": 1, "t_max": 10, "yaw_offset": 5}, record=True); a = np.array(tr)
    np.savetxt(R / f"path_single_{c}.csv", a[::2], delimiter=",", fmt="%.4f", header="t,x,y,z,yaw_rad,pitch_rad,state,m1,m2,m3,m4", comments="")
    (R / f"scene_single_{c}.xml").write_text(x); ax[0].plot(a[:, 1], a[:, 3], color=col, lw=2, label=lab)
ax[0].add_patch(plt.Circle((3.5, 2), .275, color="#c22", alpha=.75)); ax[0].set(xlabel="Forward x (m)", ylabel="Height z (m)", title="Single waypoint, 5° initial aim error", aspect="equal", xlim=(-.5, 6), ylim=(1, 4.5)); ax[0].legend(frameon=False, loc="upper left")
for c, col in (("delivered", C1), ("proposed", C2)):
    r, e, t, tr, x = B.run({**Q.RECT, "controller": c, "seed": 1}, record=True); a = np.array(tr); ax[1].plot(a[:, 1], a[:, 2], color=col, lw=2)
    np.savetxt(R / f"path_rectangle_{c}.csv", a[::2], delimiter=",", fmt="%.4f", header="t,x,y,z,yaw_rad,pitch_rad,state,m1,m2,m3,m4", comments="")
for i, p in enumerate(B.RECT): ax[1].add_patch(plt.Circle(p, .275, color="#c22", alpha=.75)); ax[1].text(p[0], p[1], i + 1, color="w", ha="center", va="center")
ax[1].add_patch(plt.Rectangle((-3, -1.5), 10, 5, fill=False, ls="--", color=G)); ax[1].set(xlabel="x (m)", ylabel="y (m)", title="Rectangle course: neither completes it", aspect="equal", xlim=(-3.4, 7.4), ylim=(-2, 4))
fig.tight_layout(); fig.savefig(R / "Flight_Paths.png", dpi=150)
rows = list(csv.DictReader(open(H.parent / "rev-d/verification/Structural_Cases.csv"))); names = ["M1_off_axis", "forward_ring_contact", "aft_ring_contact", "M2_up", "M1_thrust"]
v = lambda r, c: next(float(x["max_motion_mm"]) for x in rows if x["revision"] == r and x["run"] == "fine" and x["case"] == c)
fig, ax = plt.subplots(figsize=(9, 4)); y = np.arange(5)
for k, (r, col) in enumerate((("C", C1), ("D", C2))):
    b = ax.barh(y + (k - .5) * .38, [v(r, c) for c in names], .36, color=col, label=f"Rev {r}"); ax.bar_label(b, fmt="%.3f", padding=3)
ax.set_yticks(y, ["Forward off-axis", "Forward guard knock", "Aft guard knock", "Aft thrust up", "Forward thrust"]); ax.invert_yaxis(); ax.set(xlabel="Largest frame movement (mm), matched fine mesh, E = 2500 MPa", xlim=(0, .66)); ax.legend(frameon=False, loc="lower right")
fig.tight_layout(); fig.savefig(H.parent / "rev-d/Engineering_Comparison.png", dpi=150)

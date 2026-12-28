"""Lift at likely fills, neutral volume, pitch trim versus forward thrust, and the padded-ROI trigger distance."""
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy>=2"]
# ///
import json, sys
from math import pi, asin, degrees, tan, radians, sqrt
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = json.loads((R / "rev-d/CAD_Checks.json").read_text())["detailed_packaging"]
dry, V, zc, zcg = p["total_g_excluding_helium"], p["envelope_liters"], p["envelope_center_mm"][2], p["cg_mm"][2]
RD, RHE = 287.05, 2077.1
rows = []
for name, T, P, purity, fill in [("Sea level 20 C, 99% He", 20, 101325, .99, 1), ("Bethlehem gym 22 C, 1000 hPa, 97% He", 22, 100000, .97, 1),
        ("Warm 30 C, 1000 hPa, 95% He", 30, 100000, .95, 1), ("Denver-like 22 C, 840 hPa, 97% He", 22, 84000, .97, 1),
        ("Sea level 20 C, 99% He, 80% fill", 20, 101325, .99, .8)]:
    ra = P / (RD * (T + 273.15)); rg = purity * P / (RHE * (T + 273.15)) + (1 - purity) * ra
    lift = (ra - rg) * V * fill
    rows.append(dict(case=name, air_g_per_L=round(ra, 4), net_lift_g_per_L=round(ra - rg, 4), gross_net_lift_g=round(lift, 1),
                     minus_dry_mass_g=round(lift - dry, 1), neutral_volume_L=round(dry / (ra - rg), 1),
                     within_10gf_without_ballast=abs(lift - dry) <= 10))
mg = lambda g: g * 1e-3 * 9.81
# Moment about the envelope centre: thrust line below drag centre, weight below buoyancy centre.
arm_t, arm_w = (zc - 5) / 1000, (zc - zcg) / 1000
trim = []
for pwm in (20, 40, 80, 120, 180, 255):
    T = 2 * .245 * pwm / 255; s = T * arm_t / (mg(dry) * arm_w)
    trim.append(dict(forward_pwm_each=pwm, total_forward_N=round(T, 3), steady_pitch_deg=round(degrees(asin(s)), 1) if s < 1 else None))
f = 160 / tan(radians(57.4 / 2)); a = 29500 ** .5
geom = []
for label, w in (("delivered code: padded ROI", a - 60), ("Rev C screen assumption: true box", a)):
    half = w / 2 / f; d = .275 * sqrt(1 + half * half) / half
    geom.append(dict(model=label, blob_px=round(w, 1), camera_to_balloon_centre_m=round(d, 3), gap_to_contact_m=round(d - (.585 - .0364), 3)))
out = dict(dry_mass_g=dry, modeled_volume_L=V, lift=rows, thrust_moment_arm_mm=arm_t * 1000, weight_moment_arm_mm=arm_w * 1000,
           forward_thrust_for_90deg_pitch_N=round(mg(dry) * arm_w / arm_t, 3), pitch_trim_linear_pwm=trim, turn_trigger_geometry_level_target=geom)
(Path(__file__).parent / "Trim_and_Buoyancy.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))

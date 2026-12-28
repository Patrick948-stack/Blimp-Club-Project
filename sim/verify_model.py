"""Checks the configured scene against hand calculations before any controller result is used."""
import json, mujoco, numpy as np
from math import asin, degrees, pi, sqrt
import blimp_sim as B
def go(thr, secs=60, **kw):
    cfg = {**B.BASE, "balloons": [(50, 50)], "start": (0, 0), "heading": 0, **kw}
    xml, disp, bal = B.scene(cfg); m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m); b = m.body("blimp").id
    d.ctrl[:] = thr; mujoco.mj_forward(m, d); z0 = d.xpos[b][2]
    for _ in range(int(secs / m.opt.timestep)):
        d.qfrc_applied[:] = 0; mujoco.mj_applyFT(m, d, np.array([0, 0, disp * 9.81]), np.zeros(3), d.xpos[b], b, d.qfrc_applied); mujoco.mj_step(m, d)
    R = d.xmat[b].reshape(3, 3); return m, d, b, d.xpos[b][2] - z0, degrees(asin(R[2, 0])), np.linalg.norm(d.qvel[:3])
m, d, b, dz, pitch, v = go(np.zeros(4), 30)
com = d.subtree_com[b] - d.xpos[b]; mass = m.body_subtreemass[b]
out = {"neutral_hover_30s": dict(drift_z_m=round(dz, 4), pitch_deg=round(pitch, 3), model_mass_g=round(mass * 1000, 2)),
       "cg_below_envelope_centre_mm": round(-com[2] * 1000, 1)}
F = 2 * .245 * 40 / 255
T = np.array([40 / 255 * .245, 0, 0, 40 / 255 * .245])
m, d, b, dz, pitch, v = go(T, 60)
s = F * .2465 / (mass * 9.81 * -com[2])
Cd = 0.5; A = pi * B.E[1] * B.E[2]
out["forward_pwm_40"] = dict(sim_pitch_deg=round(pitch, 2), hand_pitch_deg=round(degrees(asin(s)), 2), sim_speed_m_s=round(v, 3),
    hand_speed_m_s_flat_Cd_0p5=round(sqrt(2 * F / (1.204 * Cd * A)), 3), note="hand speed ignores pitch-induced lift and climb")
m, d, b, dz, pitch, v = go(np.zeros(4), 60, net_buoyancy_g=5)
out["plus_5g"] = dict(sim_climb_m_s=round(v, 3), hand_climb_m_s=round(sqrt(2 * .005 * 9.81 / (1.204 * .5 * pi * B.E[0] * B.E[1])), 3))
json.dump(out, open(B.HERE / "Model_Checks.json", "w"), indent=1); print(json.dumps(out, indent=1))

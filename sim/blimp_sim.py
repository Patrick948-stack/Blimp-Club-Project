"""Configured ESP-FLY contact simulation in MuJoCo driven by the compiled club StateMachine.cpp.

Real code: src/StateMachine.cpp + motor.cpp, compiled unmodified ("delivered") or with the Rev D proposal.
Proxies: camera and blob detector (ray-cast spheres, perfect colour), IMU yaw rate, PWM-to-thrust law,
envelope as a rigid ellipsoid with MuJoCo's ellipsoid fluid model, balloons on six-link tethers.
CAD frame: +X forward, +Y left, +Z up; body origin = envelope centre. SI units.
"""
import ctypes, hashlib, json, sys
from math import cos, pi, radians, sin, tan
from pathlib import Path
import mujoco
import numpy as np

HERE = Path(__file__).resolve().parent
C = np.array([-6.0, 0, 251.5])                       # envelope centre in CAD mm
E = np.array([310.0, 275.0, 215.0]) / 1000
cad = lambda x, y, z: (np.array([x, y, z], float) - C) / 1000
CAM = cad(30.4, 0, -5)
M = [("m1", cad(19.5, -56.125, 5), (1, 0, 0)), ("m2", cad(-43, 0, 22), (0, 0, 1)),
     ("m3", cad(-43, 0, -22), (0, 0, -1)), ("m4", cad(19.5, 56.125, 5), (1, 0, 0))]
F = 160 / tan(radians(57.4 / 2)); FV = 120 / tan(radians(44.6 / 2))
RECT = [(0, 0), (4, 0), (4, 2), (0, 2)]
BASE = dict(controller="delivered", balloons=RECT, order=[0, 1, 2, 3, 0], start=(0, 1.0), heading=-90.0,
            z_offset=0.0, yaw_offset=0.0, t_max=60.0, tmax_N=0.245, thrust_law="linear", mismatch=0.0,
            net_buoyancy_g=0.0, ballast_x_mm=0.0, trim_cg_x_mm=0.0, balloon_r=0.275, balloon_lift_g=20.0,
            control_hz=20.0, latency_frames=1, drop_prob=0.0, blackout=None, gust=0.0, seed=0, balloon_dz=0.0,
            stop_after_first=False)
_cad = next(p for p in (HERE.parent / "rev-d/CAD_Checks.json", HERE.parent / "hardware/rev-d/CAD_Checks.json") if p.exists())
DRY = json.loads(_cad.read_text())["detailed_packaging"]


def scene(cfg):
    v = lambda a: " ".join(f"{q:.6g}" for q in a)
    he = 0.0136; dry = DRY["total_g_excluding_helium"] / 1000
    disp = 1.204 * 4 / 3 * pi * float(np.prod(E))
    ballast = max(1e-5, disp - he - dry - cfg["net_buoyancy_g"] / 1000)
    env, motors = 0.018, 0.00225
    # Remaining dry mass placed so the model CG matches CAD_Checks.json.
    rest = dry - env - 4 * motors
    cg = cad(*DRY["cg_mm"]) * dry
    pos = (cg - motors * sum(m[1] for m in M)) / rest
    pos = pos + np.array([cfg["trim_cg_x_mm"] / 1000 * dry / rest, 0, 0])
    rings = []
    for k, (n, c, ax) in enumerate(M):
        for i in range(12):
            p = []
            for a in (2 * pi * i / 12, 2 * pi * (i + 1) / 12):
                q = np.array([0, cos(a), sin(a)]) if ax[0] else np.array([cos(a), sin(a), 0])
                p.append(c + 0.01805 * q)
            rings.append(f'<geom class="guard" name="g{k}_{i}" fromto="{v(p[0])} {v(p[1])}" size="0.0018"/>')
    rails = [((-17, 10), (-7, 56)), ((14, 10), (8, 56)), ((-17, -10), (-7, -56)), ((14, -10), (8, -56))]
    rails = [f'<geom class="guard" name="rail{i}" fromto="{v(cad(*a, 0))} {v(cad(*b, 0))}" size="0.0015"/>' for i, (a, b) in enumerate(rails)]
    rails.append(f'<geom class="guard" name="tail" fromto="{v(cad(-12, 0, 0))} {v(cad(-43, 0, 0))}" size="0.003"/>')
    bal, act = [], []
    zc, r = 2.0 + cfg["balloon_dz"], cfg["balloon_r"]
    L = (zc - r) / 6
    foil = 0.025; grav = 1 + (foil + cfg["balloon_lift_g"] / 1000) / foil - 1
    for i, (x, y) in enumerate(cfg["balloons"]):
        s, e = f'<body name="t{i}_0" pos="{x} {y} 0">', "</body>"
        for j in range(6):
            if j: s += f'<body name="t{i}_{j}" pos="0 0 {L:.5f}">'; e += "</body>"
            s += (f'<joint type="ball" damping="2e-6"/><geom class="tether" name="l{i}_{j}" fromto="0 0 0 0 0 {L:.5f}"/>')
        s += (f'<body name="b{i}" pos="0 0 {L + r:.5f}" gravcomp="{grav:.4f}"><geom name="b{i}" type="sphere" size="{r}" mass="{foil}" '
              f'contype="2" conaffinity="1" rgba=".9 .1 .1 1" fluidshape="ellipsoid" solref="0.03 1"/></body>')
        bal.append(s + e)
    ms = "".join(f'<site name="{n}" pos="{v(c)}"/><geom type="sphere" size="0.004" pos="{v(c)}" mass="{motors}" contype="0" conaffinity="0"/>' for n, c, _ in M)
    act = "".join(f'<general name="{n}" site="{n}" gear="{v(a)} 0 0 0" dyntype="filterexact" dynprm="0.08" ctrlrange="0 1" ctrllimited="true"/>' for n, _, a in M)
    yaw = radians(cfg["heading"] + cfg["yaw_offset"])
    return f"""<mujoco model="esp_fly_rev_d_contact"><compiler angle="radian"/>
<option timestep="0.005" integrator="implicitfast" density="1.204" viscosity="1.8e-5" wind="0 0 0"/>
<default><default class="guard"><geom type="capsule" mass="0" contype="4" conaffinity="8" friction="0.3" solref="0.01 1"/></default>
<default class="tether"><geom type="capsule" size="0.0015" mass="0.0002" contype="8" conaffinity="4" friction="0.3" solref="0.01 1"/></default></default>
<visual><global offwidth="1280" offheight="720"/><quality shadowsize="4096"/></visual>
<asset><texture name="sky" type="skybox" builtin="gradient" rgb1=".85 .9 .94" rgb2=".6 .7 .78" width="64" height="64"/></asset>
<worldbody><light pos="2 1 6" dir="0 0 -1" diffuse=".7 .7 .7"/><light pos="-3 -4 5" dir=".5 .6 -.6" diffuse=".4 .4 .4"/>
<geom name="floor" type="plane" size="8 6 .1" rgba=".75 .78 .8 1" contype="1" conaffinity="1"/>
<body name="blimp" pos="{cfg['start'][0]} {cfg['start'][1]} {2 + cfg['z_offset']}" quat="{cos(yaw/2)} 0 0 {sin(yaw/2)}"><freejoint/>
<geom name="envelope" type="ellipsoid" size="{v(E)}" mass="{env}" shellinertia="true" contype="1" conaffinity="3" rgba=".55 .75 .87 .55" fluidshape="ellipsoid" solref="0.03 1"/>
<geom name="helium" type="ellipsoid" size="{v(E * .999)}" mass="{he}" contype="0" conaffinity="0" rgba="0 0 0 0"/>
<geom name="gondola" type="box" size=".018 .010 .005" pos="{v(pos)}" mass="{rest}" contype="0" conaffinity="0" rgba=".15 .35 .5 1"/>
<geom name="ballast" type="sphere" size=".004" pos="{v(cad(cfg['ballast_x_mm'], 0, -6))}" mass="{ballast}" contype="0" conaffinity="0"/>
{ms}{''.join(rings)}{''.join(rails)}</body>{''.join(bal)}</worldbody><actuator>{act}</actuator></mujoco>""", disp, ballast


def camera(cam, R, targets, center, rng, cfg, lock):
    """Blob list at 160x120, returned in 320x240 pixels. Largest component wins, limited to the locked ROI."""
    best = None
    A = R.T
    env_o = A @ (cam - center)
    for idx, (p, rad) in enumerate(targets):
        q = A @ (p - cam)
        d2 = q @ q
        if q[0] < -rad or d2 > 14.0 ** 2: continue
        if q[0] > rad * 1.05:
            m = rad * 1.35 / max(q[0] - rad, 0.05)
            u0, u1 = 160 + F * (-q[1] / q[0] - m), 160 + F * (-q[1] / q[0] + m)
            v0, v1 = 120 + FV * (-q[2] / q[0] - m), 120 + FV * (-q[2] / q[0] + m)
        else: u0, u1, v0, v1 = 0, 320, 0, 240
        i0, i1 = int(max(0, u0) // 2), int(min(320, u1) // 2 + 1); j0, j1 = int(max(0, v0) // 2), int(min(240, v1) // 2 + 1)
        i1, j1 = min(i1, 160), min(j1, 120)
        if i1 <= i0 or j1 <= j0: continue
        U, V = np.meshgrid(np.arange(i0, i1) * 2 + 1.0, np.arange(j0, j1) * 2 + 1.0)
        ray = np.stack([np.ones_like(U), -(U - 160) / F, -(V - 120) / FV], -1)
        a = (ray ** 2).sum(-1); b = ray @ q; disc = b * b - a * (d2 - rad * rad)
        hit = disc > 0
        t = np.where(hit, (b - np.sqrt(np.maximum(disc, 0))) / a, np.inf); hit &= t > 0
        dd, oo = ray / E, env_o / E
        a2 = (dd ** 2).sum(-1); b2 = dd @ oo; c2 = oo @ oo - 1; disc2 = b2 * b2 - a2 * c2
        te = np.where(disc2 > 0, (-b2 - np.sqrt(np.maximum(disc2, 0))) / a2, np.inf)
        hit &= ~((te > 0) & (te < t))
        if lock is not None:
            x, y, w, h = lock
            hit &= (U >= x) & (U < x + w) & (V >= y) & (V < y + h)
        n = int(hit.sum()) * 4
        if n >= (50 if lock is not None else 100) and (best is None or n > best[0]):
            ys, xs = np.nonzero(hit)
            best = (n, int((xs.min() + i0) * 2), int((ys.min() + j0) * 2), int((xs.max() - xs.min() + 1) * 2),
                    int((ys.max() - ys.min() + 1) * 2), int(U[hit].mean()), int(V[hit].mean()), idx)
    if best is None or rng.random() < cfg["drop_prob"]: return None
    return best


def run(over, record=False):
    cfg = {**BASE, **over}
    rng = np.random.default_rng(cfg["seed"])
    xml, disp, ballast = scene(cfg)
    m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
    lib = ctypes.CDLL(str(HERE / "build" / f"{cfg['controller']}.so"))
    lib.sm_new.restype = ctypes.c_void_p
    lib.sm_step.argtypes = [ctypes.c_void_p, ctypes.c_ulong] + [ctypes.c_int] * 4 + [ctypes.c_uint, ctypes.c_float, ctypes.POINTER(ctypes.c_int)]
    lib.sm_free.argtypes = [ctypes.c_void_p]
    sm = lib.sm_new(); out = (ctypes.c_int * 4)()
    bid = m.body("blimp").id; gid = {i: m.geom(i).name for i in range(m.ngeom)}
    nb = len(cfg["balloons"]); bids = [m.body(f"b{i}").id for i in range(nb)]
    buoy = np.array([0, 0, disp * 9.81])
    mujoco.mj_forward(m, d)
    dt = m.opt.timestep; every = round(1 / cfg["control_hz"] / dt)
    lock, queue, state = None, [], 3
    events, order_i, last_touch, contact_first = [], 0, {}, {}
    turns, tether_guard, disk_hits, traj = [], 0, 0, []
    guard_t0 = disk_t0 = None; wind = np.zeros(3); max_pitch = 0.0; left_arena = None; ceiling = 0.0; m3_used = 0
    gain = np.array([1 + cfg["mismatch"], 1, 1, 1 - cfg["mismatch"]])
    for k in range(int(cfg["t_max"] / dt)):
        t = k * dt; pos = d.xpos[bid]; R = d.xmat[bid].reshape(3, 3)
        if k % every == 0:
            tg = [(d.xpos[b].copy(), cfg["balloon_r"]) for b in bids]
            blob = camera(pos + R @ CAM, R, tg, pos, rng, cfg, lock)
            if cfg["blackout"] and cfg["blackout"][0] <= t < cfg["blackout"][1]: blob = None
            if blob:                                   # same arithmetic as Vision::buildVisionData()
                n, x, y, w, h, cx, cy, idx = blob
                rx, ry = max(0, x - 30), max(0, y - 30)
                lock = (rx, ry, min(320 - rx, w + 60), min(240 - ry, h + 60))
                msg = (cx, cy, lock[2], lock[3], n, idx)
            else: lock, msg = None, (0, 0, 0, 0, 0, -1)
            queue.append(msg); msg = queue.pop(0) if len(queue) > cfg["latency_frames"] else (0, 0, 0, 0, 0, -1)
            tz = float(d.qvel[5]) + rng.normal(0, 0.01)
            new = lib.sm_step(sm, int(t * 1000), *msg[:4], msg[4], tz, out)
            if new == 2 and state != 2: turns.append(dict(t=round(t, 2), target_seen=msg[5]))
            state = new
            u = np.array(out[:]) / 255.0; m3_used += out[2] > 0
            if cfg["thrust_law"] == "quadratic": u = u ** 2
            d.ctrl[:] = np.clip(u, 0, 1) * cfg["tmax_N"] * gain
            if cfg["gust"]:
                wind += 0.05 * (-wind) + cfg["gust"] * np.sqrt(0.1) * rng.normal(size=3) * [1, 1, .3]; m.opt.wind[:] = wind
            if record: traj.append([t, *pos, float(np.arctan2(R[1, 0], R[0, 0])), float(-np.arcsin(np.clip(R[2, 0], -1, 1))) * -1, state, *out[:]])
        d.qfrc_applied[:] = 0
        mujoco.mj_applyFT(m, d, buoy, np.zeros(3), pos, bid, d.qfrc_applied)
        mujoco.mj_step(m, d)
        max_pitch = max(max_pitch, abs(float(np.degrees(np.arcsin(np.clip(R[2, 0], -1, 1)))))); ceiling = max(ceiling, float(pos[2]))
        if left_arena is None and (abs(pos[0] - 2) > 5 or abs(pos[1] - 1) > 2.5 or pos[2] > 6): left_arena = round(t, 2)
        gh = False
        for c in d.contact[: d.ncon]:
            a, b = gid[c.geom1], gid[c.geom2]
            for p, q in ((a, b), (b, a)):
                if p[0] == "b" and p[1:].isdigit() and (q == "envelope"):
                    i = int(p[1:])
                    if t - last_touch.get(i, -9) > 1.0: events.append(dict(t=round(t, 2), balloon=i + 1, ordered=False))
                    last_touch[i] = t; contact_first.setdefault(i, round(t, 2))
                    if order_i < len(cfg["order"]) and cfg["order"][order_i] == i:
                        events.append(dict(t=round(t, 2), balloon=i + 1, ordered=True)); order_i += 1
                if p[0] == "l" and (q.startswith("g") and "_" in q or q.startswith(("rail", "tail"))): gh = True
        tether_guard += gh; guard_t0 = guard_t0 or (round(t, 2) if gh else None)
        # Tether segment through any swept rotor disk (radius 15.5, half depth 1.7 mm)
        if k % 4 == 0:
            for i in range(nb):
                if np.hypot(*(d.xpos[bids[i]] - pos)[:2]) > 0.75: continue
                for j in range(6):
                    g = m.geom(f"l{i}_{j}").id; ctr, ax = d.geom_xpos[g], d.geom_xmat[g].reshape(3, 3)[:, 2] * m.geom_size[g][1]
                    p0, p1 = R.T @ (ctr - ax - pos), R.T @ (ctr + ax - pos)
                    for n, c, axis in M:
                        ka = 0 if axis[0] else 2; s0, s1 = p0[ka] - c[ka], p1[ka] - c[ka]
                        if s0 * s1 < 0:
                            h = p0 + (p1 - p0) * s0 / (s0 - s1) - c; h[ka] = 0
                            if h @ h < 0.0155 ** 2: disk_hits += 1; disk_t0 = disk_t0 or round(t, 2)
        if left_arena is not None: break
        if cfg["stop_after_first"] and contact_first and t > min(contact_first.values()) + 4: break
        if order_i >= len(cfg["order"]) and not cfg["stop_after_first"]: break
    lib.sm_free(sm)
    fc = contact_first.get(cfg["order"][0]); ft = turns[0]["t"] if turns else None
    res = dict(scene_sha256=hashlib.sha256(xml.encode()).hexdigest()[:16], mujoco=mujoco.__version__, sim_end_s=round(t, 2), ballast_g=round(ballast * 1000, 2),
               first_contact_s=fc, first_turn_s=ft, contact_before_turn=bool(fc is not None and (ft is None or fc <= ft)),
               contact_minus_turn_s=None if fc is None or ft is None else round(fc - ft, 2),
               ordered_completed=order_i, ordered_required=len(cfg["order"]), completed=order_i >= len(cfg["order"]),
               lap_s=round(events[-1]["t"] - fc, 2) if order_i >= len(cfg["order"]) and len(cfg["order"]) > 1 else None, left_arena_s=left_arena,
               max_height_m=round(ceiling, 2), max_abs_pitch_deg=round(max_pitch, 1), m3_frames=int(m3_used),
               tether_touch_guard_s=round(tether_guard * dt, 2), tether_in_rotor_disk_s=round(disk_hits * 4 * dt, 2), first_disk_s=disk_t0)
    return (res, events, turns, traj, xml) if record else (res, events, turns)


if __name__ == "__main__":
    over = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    res, ev, turns, *_ = run(over)
    print(json.dumps(res, indent=1)); print("events", ev); print("turns", turns)

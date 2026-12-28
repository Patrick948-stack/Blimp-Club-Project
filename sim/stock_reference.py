"""Headless replay of the unmodified MochiSwarm race scene with its own controller and tracker.

python stock_reference.py --repo /path/to/mochi-swarm-sim [--seconds 240]
Reference only: a different robot (about 1 m sphere, tilting motors), not ESP-FLY.
"""
import argparse, json, subprocess, sys
from pathlib import Path
import mujoco as mj, numpy as np
a = argparse.ArgumentParser(); a.add_argument("--repo", required=True); a.add_argument("--seconds", type=float, default=240); a = a.parse_args()
sys.path.insert(0, a.repo); np.random.seed(0)
from src.controller import Controller
from src.definitions import Action
from src.disturbance.turbulence import TurbulenceField
from src.preferences import *
from src.state.auto_gate_sequence_state import AutoGateSequenceState
from src.vision.camera_config import CameraConfig; CC = CameraConfig()
from src.vision.target_tracker import TargetTracker
m = mj.MjModel.from_xml_path(a.repo + "/models/mochi_BlimpRace_balloon_course.xml"); d = mj.MjData(m)
c = Controller(m, d); c.state_machine.current_state = AutoGateSequenceState(); c.action_states[Action.ARMED] = True
m.vis.global_.offwidth, m.vis.global_.offheight = max(CC.width, 640), max(CC.height, 480)
R = mj.Renderer(m, CC.height, CC.width); T = TargetTracker(); turb = TurbulenceField(); b = m.body("blimp").id
mj.set_mjcb_control(c.control_step)
nxt, touch, path = 0.0, {}, []
while d.time < a.seconds:
    turb.update(float(d.time), float(m.opt.timestep)); turb.apply_to_data(d, b); mj.mj_step(m, d)
    for k in d.contact[: d.ncon]:
        n = {m.geom(k.geom1).name, m.geom(k.geom2).name}
        if "balloon" in n:
            for q in n:
                if q.startswith("balloon_") and q not in touch: touch[q] = round(d.time, 2)
    if d.time >= nxt:
        nxt += CC.period; R.update_scene(d, camera="nicla_vision"); rgb = R.render().copy(); e = c.get_tracking_expectation()
        c.update_camera_frame(rgb, rgb, rgb, d.time, tracking_result=T.update(rgb, d.time, expected_color=e["expected_color"], expected_shape=e["expected_shape"], expected_label=e["expected_label"]))
        path.append([round(float(v), 3) for v in (d.time, *d.xpos[b])])
mj.set_mjcb_control(None)
out = dict(repo_commit=subprocess.run(["git", "-C", a.repo, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(), mujoco=mj.__version__, seconds=a.seconds,
           first_contact_s_by_balloon=touch, controller_sequence_index=c.state_machine.current_state.sequence_index, final_position=path[-1])
Path(__file__).with_name("results").mkdir(exist_ok=True); json.dump(out, open(Path(__file__).parent / "results/stock_reference.json", "w"), indent=1); print(out)

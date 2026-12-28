"""Run and postprocess CalculiX linear static screening for the ESP-FLY frame."""
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.4.2"]
# ///
import argparse
import json
import os
import subprocess
from pathlib import Path

import numpy as np

CASES = {
    "M1_thrust": {"m1": (0.245, 0, 0)},
    "forward_pair": {"m1": (0.245, 0, 0), "m4": (0.245, 0, 0)},
    "M2_up": {"m2": (0, 0, 0.245)},
    "saddle_static": {"normal": (0, 0, -0.42)},
    "saddle_asymmetric": {"asymmetric": (0, 0, -0.84)},
    "M3_down": {"m3": (0, 0, -0.245)},
    "M1_off_axis": {"m1": (0.245, 0, 0.1)},
    "forward_ring_contact": {"contact": (-0.245, 0, 0)},
    "M2_lateral": {"m2": (0, 0.1, 0.245)},
    "aft_ring_contact": {"aftcontact": (0, 0, 0.245)},
}
ROTORS = {
    "M1": ([19.5, -56.125, 5], [1, 0, 0], "m1", 1.845),
    "M4": ([19.5, 56.125, 5], [1, 0, 0], "m4", 1.845),
    "M2": ([-43, 0, 22], [0, 0, 1], "m2", 1.45),
    "M3": ([-43, 0, -22], [0, 0, -1], "m3", 1.45),
}


def set_exact_clearance(cad_checks):
    """Use the exact CAD sweep-to-frame distances of the revision being solved."""
    gaps = json.loads(Path(cad_checks).read_text())["minimum_sweep_to_frame_mm"]
    for name, gap in gaps.items():
        ROTORS[name[:2]] = (*ROTORS[name[:2]][:3], gap)


def read_frd(path, count):
    values = {}
    kind = None
    with path.open() as file:
        for line in file:
            if line.startswith(" -4"):
                name = line[5:17].strip()
                if name in ("DISP", "STRESS", "FORC"):
                    kind = name
                    values[kind] = np.full((count, 6 if kind == "STRESS" else 3), np.nan)
            elif line.startswith(" -3"):
                kind = None
            elif kind and line.startswith(" -1"):
                index = int(line[3:13]) - 1
                fields = values[kind].shape[1]
                values[kind][index] = [float(line[13 + 12 * i:25 + 12 * i]) for i in range(fields)]
    for key in ("DISP", "STRESS", "FORC"):
        if key not in values or not np.all(np.isfinite(values[key])):
            raise RuntimeError(f"Missing or invalid FRD data for {key}")
    return values


def norms(data):
    return np.linalg.norm(data, axis=-1)


def disk_gap(vector, axis):
    signed = vector @ axis
    radial = norms(vector - signed[:, None] * axis)
    return np.hypot(np.maximum(radial - 15.5, 0), np.maximum(np.abs(signed) - 1.7, 0))


def rotor_results(data, xyz, displacement, boundary_nodes):
    output = {}
    for label, (center, axis, mount, exact_clearance) in ROTORS.items():
        center = np.array(center)
        axis = np.array(axis)
        seat = data[f"{mount}_surface_nodes"]
        origin = np.mean(xyz[seat], axis=0)
        relative = xyz[seat] - origin
        identity = np.broadcast_to(np.eye(3), (len(seat), 3, 3))
        spins = np.cross(identity, relative[:, None, :]).transpose(0, 2, 1)
        system = np.concatenate([identity, spins], axis=2).reshape(-1, 6)
        translation, rotation = np.linalg.lstsq(system, displacement[seat].ravel(), rcond=None)[0].reshape(2, 3)
        center_motion = translation + np.cross(rotation, center - origin)
        rotated_axis = axis + np.cross(rotation, axis)
        rotated_axis /= norms(rotated_axis)

        vectors = xyz[boundary_nodes] - center
        deformed = vectors + displacement[boundary_nodes] - center_motion
        original_gaps = disk_gap(vectors, axis)
        changed_gaps = disk_gap(deformed, rotated_axis)
        # Restrict the point-based measurement to surfaces local to the spinning rotor.
        nearby = original_gaps <= 4
        local_delta = displacement[boundary_nodes] - center_motion - np.cross(rotation, vectors)
        mesh_before = float(original_gaps[nearby].min())
        mesh_after = float(changed_gaps[nearby].min())
        output[label] = {
            "hub_translation_mm": center_motion.tolist(),
            "hub_rotation_deg": float(np.degrees(norms(rotation))),
            "largest_local_relative_motion_mm": float(norms(local_delta[nearby]).max()),
            "mesh_clearance_original_mm": mesh_before,
            "mesh_clearance_deformed_mm": mesh_after,
            "estimated_change_mm": mesh_after - mesh_before,
            "estimated_remaining_mm": exact_clearance + mesh_after - mesh_before,
        }
    return output


def solve(mesh_path, output, solver, cases, modulus, load_scale, fixture="bore", ortho=None):
    data = np.load(mesh_path.with_suffix(".npz"))
    xyz = data["xyz"]
    fixed = data["annulus_surface_nodes"] if fixture == "annulus" else data["fixed_surface_nodes"]
    boundary = np.unique(data["boundary"])
    supports = np.array([[x, y, 0] for x in (-14.5, 16.5) for y in (-11.65, 11.65)])
    part = str(data["part"]) if "part" in data.files else "frame"
    near_fixture = (np.min(norms(xyz[:, None, :] - supports), axis=1) < 3
                    if part == "frame" else xyz[:, 2] > 31.725)
    summary = {
        "mesh": mesh_path.name,
        "nodes": len(xyz),
        "elements": len(data["elements"]),
        "mesh_volume_mm3": float(data["total_volume_mm3"]),
        "fixture_nodes": data["fixture_counts"].tolist(),
        "material_E_MPa": modulus,
        "material_Poisson_ratio": 0.35,
        "load_scale": load_scale,
        "fixture": fixture,
        "orthotropic_layer_ratio_and_tilt_deg": ortho,
        "cases": {},
    }
    output.mkdir(parents=True, exist_ok=True)
    # A relative path makes the archived deck portable.
    include = os.path.relpath(mesh_path.with_suffix(".inc").resolve(), output.resolve())
    for name in cases:
        force = np.zeros_like(xyz)
        for seat, force_vector in CASES[name].items():
            weights = data[f"{seat}_weights"]
            force += weights[:, None] / weights.sum() * np.array(force_vector) * load_scale
        elastic = ["*ELASTIC", f"{modulus},0.35"]
        orientation, section = [], "*SOLID SECTION,ELSET=PRINT,MATERIAL=PLA_SCREEN"
        if ortho:
            # Transversely isotropic: softer across layers. Local 3 is the build direction for a +Y tilt.
            ratio, tilt = ortho
            e3, g12 = modulus * ratio, modulus / 2.7
            c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
            elastic = ["*ELASTIC,TYPE=ENGINEERING CONSTANTS",
                       f"{modulus},{modulus},{e3},0.35,0.35,0.35,{g12},{g12 * ratio}", f"{g12 * ratio}"]
            orientation = ["*ORIENTATION,NAME=LAYERS,SYSTEM=RECTANGULAR", f"{c},0,{s},0,1,0"]
            section += ",ORIENTATION=LAYERS"
        fixset = ["*NSET,NSET=ALTFIX"] + [f"{i + 1}," for i in fixed]
        lines = [
            "*HEADING", f"ESP-FLY {name}, mm/N/MPa", f"*INCLUDE,INPUT={include}",
            *fixset, *orientation, "*MATERIAL,NAME=PLA_SCREEN", *elastic, section,
            "*BOUNDARY", "ALTFIX,1,3,0",
            "*STEP", "*STATIC",
            "*CLOAD",
        ]
        loaded_id, axis = np.nonzero(force)
        lines += [f"{node + 1},{direction + 1},{force[node, direction]:.12g}"
                  for node, direction in zip(loaded_id, axis)]
        lines += ["*NODE FILE", "U,RF", "*EL FILE", "S", "*END STEP"]
        (output / f"{name}.inp").write_text("\n".join(lines) + "\n")

        env = dict(os.environ, OMP_NUM_THREADS="2", CCX_NPROC_EQUATION_SOLVER="2",
                   OPENBLAS_NUM_THREADS="1")
        with (output / f"{name}.log").open("w") as log:
            subprocess.run([str(solver.resolve()), "-i", name], cwd=output, env=env,
                           stdout=log, stderr=subprocess.STDOUT, check=True)
        result = read_frd(output / f"{name}.frd", len(xyz))
        displacement = result["DISP"]
        stresses = result["STRESS"]
        sx, sy, sz, txy, tyz, tzx = stresses.T
        von_mises = np.sqrt(((sx - sy)**2 + (sy - sz)**2 + (sz - sx)**2) / 2 +
                            3 * (txy**2 + tyz**2 + tzx**2))
        reactions = result["FORC"][fixed]
        total_applied_force = force.sum(axis=0)
        total_reaction = reactions.sum(axis=0)
        applied_moment = np.cross(xyz, force).sum(axis=0)
        moment_error = applied_moment + np.cross(xyz[fixed], reactions).sum(axis=0)
        force_error = norms(total_reaction + total_applied_force)
        summary["cases"][name] = {
            "applied_force_N": total_applied_force.tolist(),
            "reaction_N": total_reaction.tolist(),
            "force_balance_error_N": float(force_error),
            "moment_balance_error_Nmm": float(norms(moment_error)),
            "max_displacement_mm": float(norms(displacement).max()),
            "max_loaded_node_displacement_mm": float(norms(displacement[loaded_id]).max()),
            "max_von_mises_MPa": float(von_mises.max()),
            "max_von_mises_beyond_3_mm_of_fixture_MPa": float(von_mises[~near_fixture].max()),
            "p99_von_mises_beyond_3_mm_of_fixture_MPa": float(np.percentile(von_mises[~near_fixture], 99)),
            "rotors": rotor_results(data, xyz, displacement, boundary) if part == "frame" else {},
        }
        np.savez_compressed(output / f"{name}.npz", displacement=displacement, von_mises=von_mises)
        case = summary["cases"][name]
        print(f"{output.name} {name}: max {case['max_displacement_mm']:.4f} mm, "
              f"stress {case['max_von_mises_beyond_3_mm_of_fixture_MPa']:.3f} MPa, "
              f"p99 {case['p99_von_mises_beyond_3_mm_of_fixture_MPa']:.3f} MPa, balance {force_error:.1e} N",
              flush=True)
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        if force_error > 0.002 or norms(moment_error) > 0.08:
            raise RuntimeError(f"{name}: reaction check exceeds tolerance")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mesh", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--solver", type=Path, required=True)
    parser.add_argument("--cases", nargs="+", choices=CASES, default=["M1_thrust"])
    parser.add_argument("--modulus", type=float, default=2500.0)
    parser.add_argument("--load-scale", type=float, default=1.0)
    parser.add_argument("--fixture", choices=["bore", "annulus"], default="bore")
    parser.add_argument("--ortho", nargs=2, type=float, metavar=("RATIO", "TILT"),
                        help="Cross-layer modulus ratio and print tilt about +Y in degrees")
    parser.add_argument("--cad-checks", help="CAD_Checks.json supplying exact sweep clearances")
    args = parser.parse_args()
    if args.cad_checks:
        set_exact_clearance(args.cad_checks)
    solve(args.mesh, args.output, args.solver, args.cases, args.modulus, args.load_scale,
          args.fixture, args.ortho)

"""Check the Gmsh + CalculiX tool chain against beam theory before trusting frame results.

uv run cantilever_benchmark.py OUTPUT_DIR --solver "$(command -v ccx)"
A 40 x 2.4 x 1.8 mm bar (the Rev D rail flange) fixed at one end, 0.1 N at the other.
"""
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["gmsh==4.15.2", "numpy==2.4.2"]
# ///
import argparse, json, subprocess
from pathlib import Path
import gmsh
import numpy as np
from solve_frame import read_frd

L, B, H, E, NU, F = 40.0, 2.4, 1.8, 2500.0, 0.35, 0.1

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("output", type=Path); ap.add_argument("--solver", type=Path, required=True)
a = ap.parse_args(); a.output.mkdir(parents=True, exist_ok=True)
inertia = B * H**3 / 12; G = E / (2 * (1 + NU)); kappa = 10 * (1 + NU) / (12 + 11 * NU)
bending = F * L**3 / (3 * E * inertia); shear = F * L / (kappa * G * B * H)
out = {"length_width_height_mm": [L, B, H], "E_MPa": E, "nu": NU, "tip_load_N": F,
       "theory_tip_mm": bending + shear, "theory_root_stress_MPa": 6 * F * L / (B * H**2), "meshes": {}}
for size in (1.8, 0.9, 0.6):
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 1)
    gmsh.model.occ.addBox(0, 0, 0, L, B, H); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", size); gmsh.option.setNumber("Mesh.MeshSizeMin", size)
    gmsh.model.mesh.generate(3); gmsh.model.mesh.setOrder(2)
    tags, xyz, _ = gmsh.model.mesh.getNodes(); order = np.argsort(tags); tags = tags[order]; xyz = xyz.reshape(-1, 3)[order]
    tets = np.searchsorted(tags, gmsh.model.mesh.getElementsByType(11)[1].reshape(-1, 10))
    tris = np.searchsorted(tags, gmsh.model.mesh.getElementsByType(9)[1].reshape(-1, 6)); gmsh.finalize()
    # Gmsh and CalculiX swap the last two mid-edge nodes of a ten-node tetrahedron.
    tets = tets[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]
    load = np.zeros(len(xyz)); tip = tris[np.all(np.isclose(xyz[tris][:, :, 0], L), axis=1)]
    p = xyz[tip[:, :3]]; area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2
    for k in (3, 4, 5): np.add.at(load, tip[:, k], area / 3)   # consistent load for a uniform traction
    load *= F / load.sum(); fixed = np.nonzero(np.isclose(xyz[:, 0], 0))[0]
    name = f"cantilever_{size}".replace(".", "p")
    deck = ["*NODE"] + [f"{i + 1},{x:.10g},{y:.10g},{z:.10g}" for i, (x, y, z) in enumerate(xyz)]
    deck += ["*ELEMENT,TYPE=C3D10,ELSET=E"] + [",".join(map(str, [i + 1, *(q + 1)])) for i, q in enumerate(tets)]
    deck += ["*NSET,NSET=FIX"] + [f"{i + 1}," for i in fixed]
    deck += ["*MATERIAL,NAME=M", "*ELASTIC", f"{E},{NU}", "*SOLID SECTION,ELSET=E,MATERIAL=M", "*BOUNDARY", "FIX,1,3,0", "*STEP", "*STATIC", "*CLOAD"]
    deck += [f"{i + 1},3,{-load[i]:.12g}" for i in np.nonzero(load)[0]] + ["*NODE FILE", "U,RF", "*EL FILE", "S", "*END STEP"]
    (a.output / f"{name}.inp").write_text("\n".join(deck) + "\n")
    with (a.output / f"{name}.log").open("w") as log:
        subprocess.run([str(a.solver.resolve()), "-i", name], cwd=a.output, stdout=log, stderr=subprocess.STDOUT, check=True)
    r = read_frd(a.output / f"{name}.frd", len(xyz)); (a.output / f"{name}.frd").unlink()
    tipz = -float((r["DISP"][:, 2] * load).sum() / F); mid = np.isclose(xyz[:, 2], H) & (abs(xyz[:, 0] - L / 2) < 1)
    s_mid = float(np.median(r["STRESS"][mid, 0] / (6 * F * (L - xyz[mid, 0]) / (B * H**2))))
    out["meshes"][str(size)] = {"elements": len(tets), "tip_mm": round(tipz, 5), "error_vs_theory_pct": round(100 * (tipz / (bending + shear) - 1), 2),
                                "midspan_stress_over_theory": round(s_mid, 4), "reaction_error_N": float(abs(r["FORC"][fixed, 2].sum() - F))}
(a.output / "Cantilever_Benchmark.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))

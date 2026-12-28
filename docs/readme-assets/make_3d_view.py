"""Put a light 3D copy of the Rev D frame into hardware/README.md, where GitHub lets readers spin it.

Run from the main folder:
  uv run --with cadquery --with trimesh --with fast-simplification python docs/readme-assets/make_3d_view.py
For viewing only. To print, use hardware/rev-d/Rev_D_Frame.stl.
"""
import re
import tempfile
import zipfile
from pathlib import Path

import cadquery as cq
import fast_simplification
import trimesh

TRIANGLES = 3600
PAGE = Path("hardware/README.md")
with tempfile.TemporaryDirectory() as d, zipfile.ZipFile("hardware/rev-d/Rev_D_STEP_Files.zip") as z:
    step = Path(d) / "frame.step"
    step.write_bytes(z.read(next(n for n in z.namelist() if n.endswith("Rev_D_Frame.step"))))
    v, f = cq.importers.importStep(str(step)).val().tessellate(.4, 1.0)
m = trimesh.Trimesh([p.toTuple() for p in v], f)
m.merge_vertices(digits_vertex=2)
m.update_faces(m.nondegenerate_faces())
m.remove_unreferenced_vertices()
v, f = fast_simplification.simplify(m.vertices.astype("float32"), m.faces, target_reduction=1 - TRIANGLES / len(m.faces), agg=7)
m = trimesh.Trimesh(v, f, process=False)
num = lambda x, k: "0" if abs(x) < .5 * 10 ** -k else f"{x:.{k}f}".rstrip("0").rstrip(".")
out = ["solid RevD"]
for t, n in zip(m.triangles, m.face_normals):
    pts = [" ".join(num(x, 1) for x in p) for p in t]
    if len(set(pts)) == 3:
        out.append(f"facet normal {' '.join(num(x, 1) for x in n)} outer loop vertex " + " vertex ".join(pts) + " endloop endfacet")
out.append("endsolid RevD")
block = "```stl\n" + "\n".join([out[0], " ".join(out[1:-1]), out[-1]]) + "\n```"
page = PAGE.read_text()
PAGE.write_text(re.sub(r"```stl\n.*?\n```", lambda _: block, page, flags=re.S))
print(len(out) - 2, "triangles,", len(block) // 1000, "kB")

"""Build the 3D models that readers can spin and zoom inside the README files.

Run from the main folder:
  uv run --with cadquery --with trimesh --with fast-simplification --with pymeshlab python docs/readme-assets/make_3d_view.py
For viewing only. To print, use the STL files in hardware/rev-d.
"""
import base64
import re
import tempfile
import zipfile
from pathlib import Path

import cadquery as cq
import fast_simplification
import numpy as np
import trimesh

TURN = trimesh.transformations.rotation_matrix(np.radians(-35), [0, 0, 1])  # open on a three-quarter view


def light(shape, triangles):
    v, f = shape.tessellate(.4, 1.0)
    m = trimesh.Trimesh([p.toTuple() for p in v], f)
    m.merge_vertices(digits_vertex=2)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    if len(m.faces) > triangles:
        v, f = fast_simplification.simplify(m.vertices.astype("float32"), m.faces, target_reduction=1 - triangles / len(m.faces), agg=7)
        m = trimesh.Trimesh(v, f, process=False)
    return m


def light_mesh(path, triangles):
    """Reduce a finished mesh that has no CAD file behind it."""
    import pymeshlab
    m = trimesh.load(path)
    m.merge_vertices(digits_vertex=3)
    m.update_faces(m.nondegenerate_faces())
    s = pymeshlab.MeshSet()
    s.add_mesh(pymeshlab.Mesh(m.vertices, m.faces))
    s.meshing_repair_non_manifold_edges()
    s.meshing_repair_non_manifold_vertices()
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=triangles, qualitythr=.4, preservenormal=True, planarquadric=True)
    c = s.current_mesh()
    return trimesh.Trimesh(c.vertex_matrix(), c.face_matrix(), process=False)


def layer(b):
    """Which layer of the exploded view a part belongs to, from its position."""
    size = (b.xlen, b.ylen, b.zlen)
    if b.zlen > 300 or b.zlen < 1.6 and b.xlen < 3.3 and b.ylen < 4: return None        # envelope, nuts, tiny parts
    if b.xlen < 3.1 and b.ylen < 3.1 or min(size) < 1.1 and b.zmax < 10 and b.xlen < 1.2: return None  # screws, straps
    if b.zmin > 34: return "pads"
    if b.zmin > .8 and b.zmax > 34: return "saddle"
    if b.zmin > 2.9 and b.zmax < 9.5 and abs(b.center.y) < 7: return "boards"
    if b.xmin > 23: return "camera"
    if b.xlen > 27 and b.ylen < 16 and b.zmax < 0: return "battery"
    return "motors" if b.zlen > 2.6 and (abs(b.center.y) > 40 or b.xmax < -28) and min(size) > 2.8 else None


def text(meshes, name):
    m = trimesh.util.concatenate(meshes)
    m.apply_transform(TURN)
    num = lambda x: "0" if abs(x) < .05 else f"{x:.1f}".removesuffix(".0")
    out = []
    for t, n in zip(m.triangles, m.face_normals):
        pts = [" ".join(map(num, p)) for p in t]
        if len(set(pts)) == 3:
            out.append(f"facet normal {' '.join(map(num, n))} outer loop vertex " + " vertex ".join(pts) + " endloop endfacet")
    return f"```stl\nsolid {name}\n{' '.join(out)}\nendsolid {name}\n```", len(out)


def put(page, name, meshes):
    block, n = text(meshes, name)
    s = Path(page).read_text()
    new, hits = re.subn(rf"```stl\nsolid {name}\n.*?\n```", lambda _: block, s, flags=re.S)
    assert hits == 1, f"{page} needs one stl block that starts with 'solid {name}'"
    Path(page).write_text(new)
    print(page, name, n, "triangles,", len(new) // 1000, "kB page")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d, zipfile.ZipFile("hardware/rev-d/Rev_D_STEP_Files.zip") as z:
        z.extractall(d)
        load = lambda n: cq.importers.importStep(str(next(Path(d).rglob(n))))
        frame = load("Rev_D_Frame.step").val()
        groups = {}
        for s in load("Rev_D_Assembly.step").solids().vals():
            b = s.BoundingBox()
            if b.xlen > 80 and b.zlen < 60: continue  # the frame, loaded above
            if k := layer(b): groups.setdefault(k, []).append(s)
    print({k: len(v) for k, v in groups.items()})
    size = dict(pads=60, saddle=480, boards=36, camera=40, battery=50, motors=66)
    parts = {k: [light(s, size[k]) for s in v] for k, v in groups.items()}
    body = light(frame, 2000)
    put("README.md", "Gondola", [body] + sum(parts.values(), []))
    lift = dict(pads=62, saddle=36, boards=20, camera=-14, battery=-34, motors=0)
    apart = [body] + [m.copy().apply_translation([14 if k == "camera" else 0, 0, lift[k]]) for k, v in parts.items() if k != "motors" for m in v]
    for m in parts["motors"]:
        c = m.centroid
        apart.append(m.copy().apply_translation([26, 0, 0] if abs(c[1]) > 40 else [0, 0, 24 if c[2] > 0 else -24]))
    put("hardware/README.md", "Exploded", apart)

    # The older frames, one spinnable model on each page.
    with tempfile.TemporaryDirectory() as d, zipfile.ZipFile("hardware/rev-c/Rev_C_STEP_Files.zip") as z:
        z.extractall(d)
        part = lambda n: cq.importers.importStep(str(next(Path(d).rglob(n)))).val()
        put("hardware/rev-c/README.md", "RevC", [light(part("*Frame*.step"), 2800), light(part("*Saddle*.step"), 600)])
    step = lambda n: cq.importers.importStep(f"hardware/{n}.step").val()
    put("hardware/original/README.md", "Original", [light(step("Board Housing"), 2800), light(step("Small Battery Holder"), 600)])
    page = Path("docs/index.html").read_text()  # Rev B survives only inside the interactive page
    glb = base64.b64decode(re.search(r'<script id="glbB"[^>]*>(.*?)</script>', page, re.S)[1].strip())
    scene, old = trimesh.load(trimesh.util.wrap_as_stream(glb), file_type="glb"), []
    for node in scene.graph.nodes_geometry:
        if node.startswith(("Envelope saddle", "Frame and four")):
            m = scene.geometry[scene.graph[node][1]].copy()
            m.apply_transform(scene.graph[node][0])
            m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
            m.apply_scale(1000)
            old.append(m)
    trimesh.util.concatenate(old).export("hardware/rev-b/Rev_B_View.stl")  # full detail
    put("hardware/rev-b/README.md", "RevB", [light_mesh("hardware/rev-b/Rev_B_View.stl", 3400)])

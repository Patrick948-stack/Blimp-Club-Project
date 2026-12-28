"""Mesh an ESP-FLY frame STEP file and save matching CalculiX node and element sets."""
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["gmsh==4.15.2", "numpy==2.4.2"]
# ///
import argparse
from pathlib import Path

import gmsh
import numpy as np


def write_mesh(step_path, path, max_size, part):
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Verbosity", 3)
        gmsh.option.setNumber("General.NumThreads", 2)
        gmsh.model.add("ESP_FLY")
        gmsh.model.occ.importShapes(str(step_path))
        gmsh.model.occ.synchronize()
        if len(gmsh.model.getEntities(dim=3)) != 1:
            raise ValueError("Expected one connected CAD solid")
        gmsh.option.setNumber("Mesh.MeshSizeMin", 0.11)
        gmsh.option.setNumber("Mesh.MeshSizeMax", max_size)
        gmsh.option.setNumber("Mesh.MinimumCirclePoints", 12)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
        gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
        gmsh.option.setNumber("Mesh.Algorithm3D", 1)
        gmsh.model.mesh.generate(3)
        gmsh.option.setNumber("Mesh.SecondOrderLinear", 1)
        gmsh.model.mesh.setOrder(2)
        node_tags, coordinates, _ = gmsh.model.mesh.getNodes()
        order = np.argsort(node_tags)
        nodes = node_tags[order]
        xyz = coordinates.reshape(-1, 3)[order]
        element_tags, node_tags = gmsh.model.mesh.getElementsByType(11)
        tets = np.searchsorted(nodes, node_tags.reshape(-1, 10))
        _, boundary_nodes = gmsh.model.mesh.getElementsByType(9)
        triangles = np.searchsorted(nodes, boundary_nodes.reshape(-1, 6))
        boundary_xyz = xyz[triangles[:, :3]]
        used_nodes = np.unique(tets)
        if len(used_nodes) != len(nodes):
            raise RuntimeError("Mesh contains nodes outside the volume elements")
        # Derive the edge-node correspondence between Gmsh and CalculiX.
        edge_pairs = [(0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)]
        example = xyz[tets[0]]
        edges = np.array([(example[i] + example[j]) / 2 for i, j in edge_pairs])
        order = np.linalg.norm(edges[:, None] - example[None, 4:], axis=2).argmin(axis=1)
        if len(set(order)) != 6 or not np.allclose(example[order + 4], edges):
            raise RuntimeError("Unexpected tetrahedron node order")
        tets = tets[:, [0, 1, 2, 3, *(order + 4)]]

        def radius(axis_1, axis_2, center_1, center_2):
            return np.hypot(boundary_xyz[:, :, axis_1] - center_1, boundary_xyz[:, :, axis_2] - center_2)

        def points_between(axis, lower, upper):
            return np.all((boundary_xyz[:, :, axis] >= lower) & (boundary_xyz[:, :, axis] <= upper), axis=1)

        def on_radius(radii, nominal, tolerance=0.015):
            return np.all(np.abs(radii - nominal) < tolerance, axis=1)

        def pin_holes(height_min, height_max):
            return [on_radius(radius(0, 1, x, y), 0.9)
                    & points_between(2, height_min, height_max)
                    for x in (-14.5, 16.5) for y in (-11.65, 11.65)]

        if part == "frame":
            fixed = np.zeros(len(triangles), dtype=bool)
            for x in (-14.5, 16.5):
                for y in (-11.65, 11.65):
                    fixed |= on_radius(radius(0, 1, x, y), 0.9) & points_between(2, -0.91, 0.91)
            m1 = on_radius(radius(1, 2, -56.125, 5), 3.15) & points_between(0, -0.06, 8.06)
            m4 = on_radius(radius(1, 2, 56.125, 5), 3.15) & points_between(0, -0.06, 8.06)
            m2 = on_radius(radius(0, 1, -43, 0), 3.15) & points_between(2, -0.01, 4.51)
            m3 = on_radius(radius(0, 1, -43, 0), 3.15) & points_between(2, -4.51, 0.01)
            # Localized incidental contact patch on the lower part of the forward right ring.
            tip = points_between(0, 21.69, 21.71) & points_between(2, -14, -8.75)
            tip &= points_between(1, -73, -39)
            # Rev D additions: a knock on the lowest aft guard, and a bearing-annulus fixture alternative.
            aft = points_between(2, -24.21, -24.19) & points_between(0, -80, -49)
            annulus = np.zeros(len(triangles), dtype=bool)
            for x in (-14.5, 16.5):
                for y in (-11.65, 11.65):
                    near = np.all(radius(0, 1, x, y) < 1.9, axis=1)
                    annulus |= near & (points_between(2, 0.899, 0.901) | points_between(2, -0.901, -0.899))
            selections = {"fixed": fixed, "m1": m1, "m4": m4, "m2": m2, "m3": m3, "contact": tip,
                          "aftcontact": aft, "annulus": annulus}
        else:
            pins = pin_holes(0.89, 3.11)
            selections = {"fixed": points_between(2, 34.724, 34.726),
                          "normal": np.logical_or.reduce(pins),
                          "asymmetric": pins[0] | pins[1]}
        edge_1 = boundary_xyz[:, 1] - boundary_xyz[:, 0]
        edge_2 = boundary_xyz[:, 2] - boundary_xyz[:, 0]
        areas = np.linalg.norm(np.cross(edge_1, edge_2), axis=1) / 2

        sets = {}
        for name, selected in selections.items():
            if not np.any(selected):
                raise RuntimeError(f"Mesh has no {name} faces")
            tri = triangles[selected]
            area = areas[selected]
            # Positive area-lumped traction on the three mid-side nodes per surface triangle.
            weights = np.bincount(tri[:, 3:].ravel(), weights=np.repeat(area / 3, 3), minlength=len(xyz))
            sets[name] = {"weights": weights, "surface_nodes": np.unique(tri),
                          "size_mm2": float(area.sum())}
        fixed_nodes = sets["fixed"]["surface_nodes"]
        selected_support_angles = []
        for x in (-14.5, 16.5):
            for y in (-11.65, 11.65):
                distances = np.linalg.norm(xyz[fixed_nodes, :2] - [x, y], axis=1)
                selected_support_angles.append(int(np.count_nonzero(distances < 0.95)))
        if part == "frame" and min(selected_support_angles) < 8:
            raise RuntimeError("One or more of the four saddle bores was missed")
        if part == "saddle":
            selected_support_angles = [len(fixed_nodes)]

        # Validate orientation and positive tetrahedral volume before solving.
        vectors = xyz[tets[:, 1:4]] - xyz[tets[:, [0]]]
        det = np.linalg.det(vectors)
        if np.any(det <= 0):
            raise RuntimeError(f"Non-positive tetrahedra: {np.count_nonzero(det <= 0)}")
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(path.with_suffix(".npz"), xyz=xyz, elements=tets, nodes=nodes,
                            boundary=triangles, part=part, total_volume_mm3=det.sum() / 6,
                            fixture_counts=selected_support_angles,
                            **{f"{name}_{key}": value for name, values in sets.items()
                               for key, value in values.items()})
        with path.with_suffix(".inc").open("w") as file:
            file.write("*NODE,NSET=ALLN\n")
            for node_id, point in enumerate(xyz, 1):
                file.write(f"{node_id},{point[0]:.10g},{point[1]:.10g},{point[2]:.10g}\n")
            file.write("*ELEMENT,TYPE=C3D10,ELSET=PRINT\n")
            for index, element in enumerate(tets, 1):
                integers = ",".join(str(i) for i in element + 1)
                file.write(f"{index},{integers}\n")
            file.write("*NSET,NSET=FIXTURE\n")
            for start in range(0, len(fixed_nodes), 14):
                file.write(",".join(str(i) for i in fixed_nodes[start:start + 14] + 1) + "\n")
        print(f"{len(xyz)} nodes; {len(tets)} C3D10 elements; volume {det.sum() / 6:.3f} mm³")
        print(f"Fixture nodes by hole: {selected_support_angles}")
        print("Selected traction areas (mm²):", {name: round(value["size_mm2"], 3) for name, value in sets.items()})
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--size", type=float, required=True)
    parser.add_argument("--part", choices=["frame", "saddle"], default="frame")
    args = parser.parse_args()
    write_mesh(args.step, args.output, args.size, args.part)

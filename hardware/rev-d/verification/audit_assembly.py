"""Independent solid-interference audit on exported ESP-FLY STEP geometry."""
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["cadquery==2.8.0"]
# ///
import argparse
from itertools import combinations
import json
from pathlib import Path

import cadquery as cq


def audit(path):
    assembly = cq.Assembly.importStep(str(path))
    parts = {name: cq.Compound.makeCompound(part.shapes).moved(part.loc)
             for name, part in assembly.objects.items() if part.shapes}
    # Use bounding boxes before computing exact solid intersections.
    boxes = {name: shape.BoundingBox() for name, shape in parts.items()}

    def potential_contact(a, b):
        return all(min(getattr(a, axis + "max"), getattr(b, axis + "max")) -
                   max(getattr(a, axis + "min"), getattr(b, axis + "min")) > 1e-5
                   for axis in "xyz")

    collisions = []
    for (name_a, shape_a), (name_b, shape_b) in combinations(parts.items(), 2):
        if potential_contact(boxes[name_a], boxes[name_b]):
            volume = shape_a.intersect(shape_b).Volume()
            if volume > 0.002:
                collisions.append({"a": name_a, "b": name_b, "volume_mm3": round(volume, 5)})
                print(collisions[-1], flush=True)
    critical_pairs = [
        ("Frame and four propeller rings", "Envelope saddle"),
        ("Envelope saddle", "Compliant envelope patch -12"),
        ("Envelope saddle", "Compliant envelope patch +12"),
        ("Compliant envelope patch -12", "Helium envelope placeholder"),
        ("Compliant envelope patch +12", "Helium envelope placeholder"),
        ("Frame and four propeller rings", "ESP-FLY controller and integrated driver"),
        ("Frame and four propeller rings", "1S LiPo packaging proxy"),
        ("Frame and four propeller rings", "OV2640 camera carrier"),
    ]
    gaps = [{"a": a, "b": b, "gap_mm": round(parts[a].distance(parts[b]), 5)} for a, b in critical_pairs]
    return {"part_count": len(parts), "pairs_checked": len(parts) * (len(parts) - 1) // 2,
            "volume_report_threshold_mm3": 0.002, "overlaps": collisions, "interface_distances": gaps}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("assembly", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    args.report.write_text(json.dumps(audit(args.assembly), indent=2) + "\n")

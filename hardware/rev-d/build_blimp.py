"""ESP-FLY IAR concept CAD. Dimensions in millimeters; +X forward, +Y left, +Z up."""
# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["cadquery==2.8.0", "trimesh==4.12.2"]
# ///

import argparse
import json
from itertools import combinations
from math import atan2, cos, degrees, hypot, pi, radians, tan
from pathlib import Path

import cadquery as cq
import trimesh

OUT = Path(__file__).resolve().parent
ARM_SPAN = 56.125  # Forward motor center offset measured from the original STEP.
TAIL_X = -43.0
MOTOR_D = 6.0
PROP_D = 31.0
PROP_R = PROP_D / 2
RING_ID = 34.8
RING_OD = 37.4
RING_DEPTH = 4.4
WEB = 1.8
BATTERY_X = 0.0  # Move between -6 and +6 mm for the virtual trim study.
ENVELOPE_MM = (620.0, 550.0, 430.0)
ENVELOPE_X = -6.0  # Inflated packaging proxy, not a balloon SKU.
ENVELOPE_BOTTOM = 36.5
SADDLE_Z = 34.0
AFT_POST_X = 18.60  # Rev C used 18.15, which put the post face 0.45 mm inside the ring bore.
# Rev D forward rails: slimmer flange plus a tapered web below it.
RAIL_W, RAIL_WEB_H, RAIL_WEB_T = 2.4, 1.8, 1.35
FOOT_TOP = 3.0       # Saddle foot top, below the controller underside at 3.05.
NUT_SEAT = 2.1       # Hex pocket floor. 0.9 mm of flats stop the nut turning.
NUT_AF, NUT_H = 3.2, 1.3  # ISO 4032 M1.6 maximum
POCKET_AF = 3.35     # 0.15 mm across-flats allowance; confirm with the coupon
HEAD_D, HEAD_H = 3.0, 1.6  # ISO 4762 M1.6
PLA_G_PER_MM3 = 0.00124


def box(x, y, z, dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz).translate((x, y, z)).val()


def rounded_box(x, y, z, dx, dy, dz, radius):
    return (
        cq.Workplane("XY").box(dx, dy, dz)
        .edges("|Z").fillet(radius).translate((x, y, z)).val()
    )


def tube(radius, length, start, axis=(0, 0, 1)):
    return cq.Solid.makeCylinder(radius, length, cq.Vector(*start), cq.Vector(*axis))


def bar_xy(a, b, width, thickness, z=0):
    dx, dy = b[0] - a[0], b[1] - a[1]
    dist = (dx * dx + dy * dy) ** 0.5
    return (
        cq.Workplane("XY").box(dist + width, width, thickness).edges("|Z")
        .fillet(width * 0.40).val()
        .rotate((0, 0, 0), (0, 0, 1), degrees(atan2(dy, dx)))
        .translate(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z))
    )


def wire(points, radius):
    segments = []
    for a, b in zip(points, points[1:]):
        direction = cq.Vector(*b) - cq.Vector(*a)
        segments.append(tube(radius, direction.Length, a, direction.normalized().toTuple()))
    for p in points[1:-1]:
        segments.append(cq.Workplane("XY").sphere(radius).translate(p).val())
    return segments[0] if len(segments) == 1 else segments[0].fuse(*segments[1:]).clean()


def ring(center, axis):
    # A rounded annulus with symmetric protection on either side of the rotor plane.
    annulus = tube(RING_OD / 2, RING_DEPTH, (0, 0, -RING_DEPTH / 2)).cut(
        tube(RING_ID / 2, RING_DEPTH + 2, (0, 0, -RING_DEPTH / 2 - 1))
    )
    annulus = cq.Workplane(obj=annulus).edges().fillet(0.45).val()
    if axis == "x":
        annulus = annulus.rotate((0, 0, 0), (0, 1, 0), 90)
    return annulus.translate(center)


def rotor(phase, center, axis):
    hub = tube(2.4, 3, (0, 0, -1.5))
    blades = []
    for i in range(3):
        blade = (
            cq.Workplane("XY").polyline([(1, -0.9), (5, -1.7), (13.9, -2.9),
                                          (15.1, -1.4), (14.6, 0.8), (5, 2.2), (1, 0.8)])
            .close().extrude(1.05).edges("|Z").fillet(0.35).val()
            .translate((0, 0, -0.525))
            .rotate((0, 0, 0), (0, 0, 1), phase + 120 * i)
        )
        blades.append(blade)
    shape = hub.fuse(*blades).cut(tube(0.57, 3.6, (0, 0, -1.8))).clean()
    if axis == "x":
        shape = shape.rotate((0, 0, 0), (0, 1, 0), 90)
    return shape.translate(center)


def rail_web(a, b, depth, thick):
    """Tapered web under a forward rail. Starts just outside the deck edge, deepest at the root."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = hypot(dx, dy)
    s0 = (13.3 - abs(a[1])) / abs(dy) * length
    s1 = length - 2.0
    prof = [(s0, -0.2), (s0, -0.95), (s0 + 1.2 * depth, -0.9 - depth),
            (s1, -0.9 - 0.45 * depth), (s1, -0.2)]
    web = cq.Workplane("XZ").polyline(prof).close().extrude(thick / 2, both=True).val()
    return web.rotate((0, 0, 0), (0, 0, 1), degrees(atan2(dy, dx))).translate((a[0], a[1], 0))


def board_frame(arm_width=RAIL_W, rib_height=3.45, web_h=RAIL_WEB_H, web_t=RAIL_WEB_T,
                post_x=AFT_POST_X):
    parts = [rounded_box(1, 0, 0, 39, 27, WEB, 2.7)]
    for y in (-5.5, 5.5):
        parts.append(bar_xy((16, y), (21, y), 3.4, WEB))
    for sign in (-1, 1):
        y = sign * ARM_SPAN
        # Two tapered load paths from the wide root to the original motor station.
        parts += [
            bar_xy((-17, sign * 10), (-7, y), arm_width, WEB),
            bar_xy((14, sign * 10), (8, y), arm_width, WEB),
            bar_xy((-7, y), (8, y), 3.5, WEB),
            bar_xy((-11, sign * 6), (TAIL_X, sign * 3), 3.3, WEB),
            rounded_box(4, y, 3.1, 8, 8.6, 8.8, 1.5),
        ]
        if web_h > 0:
            parts += [rail_web((-17, sign * 10), (-7, y), web_h, web_t),
                      rail_web((14, sign * 10), (8, y), web_h, web_t)]
        for x in (-11.5, 11.5):
            parts.append(tube(1.75, 2.3, (x, sign * 7, 0.75)))
        # Keep the ring mounts outside the full propeller sweep.
        for delta in (-18.52, 18.52):
            support_y = y + delta
            parts += [
                bar_xy((7, y), (12.5, support_y), 2.4, WEB),
                rounded_box(15.5, support_y, 2.0, 6.8, 2.35, 6.4, 0.85),
            ]
        parts.append(ring((19.5, y, 5), "x"))

    if rib_height > 0:
        for sign in (-1, 1):
            # Vertical webs raise the second moment of area without thickening the whole frame.
            xz = [(-12, -0.32), (TAIL_X + 2.0, -0.32), (TAIL_X + 2.0, 1.8),
                  (TAIL_X + 7, rib_height), (-21, rib_height), (-12, 0.9)]
            web = (cq.Workplane("XZ", origin=(0, sign * 3.9, 0))
                   .polyline(xz).close().extrude(0.72, both=True).val())
            parts.append(web)
    parts += [
        tube(4.65, 9, (TAIL_X, 0, -4.5)),
        rounded_box(-29.5, 0, 0, 10, 4.8, WEB, 1.5),
        rounded_box(TAIL_X - post_x, 0, 0, 2.4, 3.15, 44.8, 0.85),
        rounded_box(TAIL_X + post_x, 0, 0, 2.4, 3.15, 44.8, 0.85),
        bar_xy((TAIL_X, 0), (TAIL_X - post_x, 0), 3.4, WEB),
        bar_xy((TAIL_X, 0), (TAIL_X + post_x, 0), 3.4, WEB),
        ring((TAIL_X, 0, 22), "z"),
        ring((TAIL_X, 0, -22), "z"),
        rounded_box(22.8, 0, -4.75, 4.6, 13.4, 11.4, 1.4),
    ]
    frame = parts[0].fuse(*parts[1:]).clean()
    cuts = [
        tube(3.15, 12, (TAIL_X, 0, -6)),
        tube(1.05, 4.5, (TAIL_X, 2.4, 0), (0, 1, 0)),
    ]
    for sign in (-1, 1):
        y = sign * ARM_SPAN
        cuts.append(tube(3.15, 12, (-2, y, 5), (1, 0, 0)))
        for x in (-8, 0, 8):
            cuts.append(rounded_box(x, sign * 11.2, 0, 4, 2.5, 5, 0.95))
    for y in (-5.1, 5.1):
        cuts.append(tube(0.9, 8, (19.2, y, -5), (1, 0, 0)))
    cuts += [rounded_box(x, 0, 0, 6.0, 8.0, 5, 1.4) for x in (-15, 15)]
    cuts += [rounded_box(x, 0, 0, 4.8, 10, 5, 1.6) for x in (-5, 5)]
    cuts += [tube(0.9, 4, (x + 1, sign * 11.65, -2))
             for x in (-15.5, 15.5) for sign in (-1, 1)]
    return frame.cut(*cuts).clean()


def hex_prism(x, y, z, across_flats, height):
    """Hexagon with two flats facing +/-X so the post wall stays thick."""
    return (cq.Workplane("XY").polygon(6, across_flats / cos(pi / 6)).extrude(height).val()
            .rotate((0, 0, 0), (0, 0, 1), 30).translate((x, y, z)))


def saddle():
    plate = rounded_box(0, 0, SADDLE_Z, 42, 24, 1.45, 4.5)
    feet_and_posts = []
    for x in (-15.5, 15.5):
        for sign in (-1, 1):
            # Splayed short struts transfer patch loads to four small pads.
            y = sign * 11.65
            feet_and_posts += [
                rounded_box(x + 0.15, y + sign * 0.3, (0.9 + FOOT_TOP) / 2, 6.7, 5.4, FOOT_TOP - 0.9, 0.9),
                wire([(x - 2.15, y, 2.0), (x - 2.15, sign * 9.7, SADDLE_Z)], 1.1),
            ]
    shape = plate.fuse(*feet_and_posts).clean()
    slots = [rounded_box(x, y, SADDLE_Z, 14.0, 6.0, 4, 2.6) for x in (-12, 12) for y in (-6, 6)]
    slots += [tube(0.9, 5.0, (x + 1, sign * 11.65, 0.5)) for x in (-15.5, 15.5) for sign in (-1, 1)]
    slots += [hex_prism(x + 1, sign * 11.65, NUT_SEAT, POCKET_AF, 6.0)
              for x in (-15.5, 15.5) for sign in (-1, 1)]
    return shape.cut(*slots).clean()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Directory of original hardware STEP files")
    parser.add_argument("--arm-width", type=float, default=RAIL_W, help="Forward rail width in mm")
    parser.add_argument("--web-height", type=float, default=RAIL_WEB_H, help="Forward rail web depth in mm")
    parser.add_argument("--web-thickness", type=float, default=RAIL_WEB_T)
    parser.add_argument("--aft-post-x", type=float, default=AFT_POST_X)
    parser.add_argument("--frame-only-output", type=Path,
                        help="Export only the frame to this STEP file for a geometry study")
    parser.add_argument("--rib-height", type=float, default=3.45)
    args = parser.parse_args()
    parts = {}

    def add(name, shape, color, mass=None, group="Gondola"):
        if not shape.isValid() or not shape.Solids():
            raise ValueError(f"Invalid solid: {name}")
        parts[name] = (shape, color, mass, group)
        return shape

    print("Building frame", flush=True)
    frame = board_frame(args.arm_width, args.rib_height, args.web_height,
                        args.web_thickness, args.aft_post_x)
    if not frame.isValid() or len(frame.Solids()) != 1:
        raise ValueError("Frame is invalid or disconnected")
    if args.frame_only_output:
        frame.exportStep(str(args.frame_only_output))
        print(f"Frame volume: {frame.Volume():.3f} mm³")
        return
    print("Building suspension and components", flush=True)
    mount = saddle()
    for label, shape in [("Frame", frame), ("Envelope saddle", mount)]:
        if len(shape.Solids()) != 1:
            raise ValueError(f"{label}: {len(shape.Solids())} disconnected solids")
    add("Frame and four propeller rings", frame, "#275D88", frame.Volume() * PLA_G_PER_MM3)
    add("Envelope saddle", mount, "#6199B9", mount.Volume() * PLA_G_PER_MM3, "Suspension")
    for x in (-15.5, 15.5):
        for sign in (-1, 1):
            px, py = x + 1, sign * 11.65
            # ISO 4762 M1.6 x 5 and ISO 4032 M1.6 at catalogue maximum size. Steel, 7.85 g/cm3.
            screw = tube(0.8, 5, (px, py, -0.9)).fuse(tube(HEAD_D / 2, HEAD_H, (px, py, -0.9 - HEAD_H)))
            nut = hex_prism(px, py, NUT_SEAT, NUT_AF, NUT_H).cut(
                tube(0.81, NUT_H + 0.1, (px, py, NUT_SEAT - 0.05)))
            add(f"M1.6 saddle screw {x:g} {sign:+d}", screw, "#CBB18F", screw.Volume() * 0.00785, "Suspension")
            add(f"M1.6 saddle nut {x:g} {sign:+d}", nut, "#B4C1CB", nut.Volume() * 0.00785, "Suspension")

    add("ESP-FLY controller and integrated driver",
                rounded_box(0, 0, 3.85, 31, 18, 1.6, 0.85), "#197B60", 3.2)
    add("Controller components and USB connector",
        cq.Compound.makeCompound([box(-3, 0, 5.3, 11, 10, 1.3),
                                  box(-14, 0, 5.9, 5, 8, 2.5),
                                  box(9, 4, 5.3, 5, 5, 1.3)]), "#A7B9C6", 0)
    add("MPU6050 breakout", rounded_box(4.8, 0, 8.65, 15.2, 12, 1.5, 0.6), "#6248A7", 1.1)
    add("IMU insulating pad",
        rounded_box(4.3, 0, 6.95, 11.8, 10, 1.9, 0.45), "#253247", 0.25)
    add("Battery voltage divider",
        cq.Compound.makeCompound([box(9, -5.3, 5, 2.1, 0.9, 0.7),
                                  box(12, -5.3, 5, 2.1, 0.9, 0.7)]), "#E8B965", 0.1)
    add("1S LiPo packaging proxy", rounded_box(BATTERY_X, 0, -4.25, 28, 15, 6.7, 1.6),
                  "#DE9B46", 10.5, "Battery")
    for x in (-8, 8):
        band = wire([(x, -11.2, 1.65), (x, -11.2, -1.6), (x, -8.1, -7.95),
                     (x, 8.1, -7.95), (x, 11.2, -1.6), (x, 11.2, 1.65)], 0.35)
        cap = wire([(x, -11.2, 1.65), (x, 11.2, 1.65)], 0.35)
        add(f"Battery restraint {x:+d}", band.fuse(cap).clean(), "#3E495E", 0.24)
    add("LiPo micro connector", rounded_box(-25, -6.8, -4.2, 6, 4, 3, 0.5), "#DFDACD", 0.28)

    camera = rounded_box(26, 0, -5, 1.8, 13, 11, 0.8)
    camera = camera.cut(*(tube(0.9, 2.4, (24.8, y, -5), (1, 0, 0)) for y in (-5.1, 5.1)))
    add("OV2640 camera carrier", camera, "#2B3B47", 0.9, "Camera")
    add("Camera barrel", tube(3.35, 3.0, (26.9, 0, -5), (1, 0, 0)), "#152137", 0.35, "Camera")
    add("Camera lens", tube(2.25, 0.5, (29.9, 0, -5), (1, 0, 0)), "#76B8BA", 0, "Camera")
    for y in (-5.1, 5.1):
        add(f"Camera mounting pin {y:+g}", tube(0.8, 3.5, (23.2, y, -5), (1, 0, 0)),
            "#BCC3C9", 0.04, "Camera")
    add("Camera flex", wire([(25.25, 6.82, -3), (24.4, 7.6, -1.1), (23.2, 7.7, 1.7),
                            (21.5, 7.3, 2.35), (17, 6, 5.35), (13, 4, 5.35)], 0.45),
        "#CC793D", 0.15)

    motors = [
        ("M1 right forward", "x", (19.5, -ARM_SPAN, 5), (2, -ARM_SPAN, 5), (1, 0, 0), 6),
        ("M4 left forward", "x", (19.5, ARM_SPAN, 5), (2, ARM_SPAN, 5), (1, 0, 0), 36),
        ("M2 aft up", "z", (TAIL_X, 0, 22), (TAIL_X, 0, 2.0), (0, 0, 1), 77),
        ("M3 aft down", "z", (TAIL_X, 0, -22), (TAIL_X, 0, -2.0), (0, 0, -1), 15),
    ]
    sweeps = []
    for name, axis_name, center, start, axis, phase in motors:
        length = 14 if axis_name == "x" else 16
        can = tube(MOTOR_D / 2, length, start, axis)
        tip = tuple(a + length * b for a, b in zip(start, axis))
        shaft_length = sum((c - t) * v for c, t, v in zip(center, tip, axis))
        seat_end = 8 if axis_name == "x" else 4.5
        seat_length = seat_end - (start[0] if axis_name == "x" else abs(start[2]))
        sleeve = tube(3.15, seat_length, start, axis).cut(tube(MOTOR_D / 2, seat_length, start, axis))
        add(f"{name} retention interface", sleeve, "#253746", 0.035, "Propulsion")
        can = can.fuse(tube(0.55, shaft_length, tip, axis)).clean()
        add(f"{name} motor", can, "#A8B6BF", 1.75, "Propulsion")
        add(f"{name} propeller", rotor(phase, center, axis_name), "#E6B355", 0.45, "Propulsion")
        pos_axis = (1, 0, 0) if axis_name == "x" else (0, 0, 1)
        sweep_start = tuple(value - 1.7 * direction for value, direction in zip(center, pos_axis))
        sweeps.append((name, tube(PROP_R, 3.4, sweep_start, pos_axis), center, axis_name))

    for sign, name in ((-1, "M1"), (1, "M4")):
        add(f"{name} wire bundle",
            wire([(3, sign * 8, 5.5), (-9, sign * 20, 1.7), (-6.6, sign * 49, 1.7),
                  (-5, sign * ARM_SPAN, 2.5), (1.92, sign * ARM_SPAN, 5)], 0.45),
            "#B94D47", 0.34)
    add("M2 and M3 wire bundle",
        wire([(-13, 4.85, 5.65), (-17.2, 4.85, 5.65), (-19, 6.7, 4.35), (-28, 6.5, 1.65),
              (TAIL_X + 1.2, 6.25, 1.55), (TAIL_X, 6.5, 0), (TAIL_X, 0, 0),
              (TAIL_X, 0, 1.95)], 0.43).fuse(tube(0.43, 1.95, (TAIL_X, 0, 0), (0, 0, -1))).clean(), "#B94D47", 0.42)
    battery_lead = wire([(BATTERY_X - 14.55, 0, -4.55), (-19, -3.7, -4.3),
                         (-21, -6.8, -4.2), (-21.95, -6.8, -4.2)], 0.5)
    power_lead = wire([(-28.05, -6.8, -4.2), (-28.9, -6.8, -4.2), (-29.4, -9.4, -3.6), (-23, -12, -2.6),
                       (-21.5, -14.9, 1.65), (-21.5, -14.9, 5.75),
                       (-19.5, -7, 5.75), (-12, -7, 5.75)], 0.5)
    add("Battery wire bundle", cq.Compound.makeCompound([battery_lead, power_lead]), "#B94D47", 0.4)

    ex, ey, ez = ENVELOPE_MM
    envelope_center = (ENVELOPE_X, 0, ENVELOPE_BOTTOM + ez / 2)
    # Axis-aligned ellipsoid via sphere, affine transform and translation.
    transform = cq.Matrix([[ex/2, 0, 0, ENVELOPE_X], [0, ey/2, 0, 0], [0, 0, ez/2, envelope_center[2]]])
    envelope = cq.Workplane("XY").sphere(1).val().transformGeometry(transform)
    for x in (-12, 12):
        bottom, top = SADDLE_Z + 0.725, ENVELOPE_BOTTOM + 2
        foam = rounded_box(x, 0, (bottom + top) / 2, 20, 23, top - bottom, 5).cut(envelope)
        add(f"Compliant envelope patch {x:+d}", foam, "#BEC9A3", 0.5, "Suspension")
    add("Helium envelope placeholder", envelope, "#A0CEE6", 18.0, "Envelope")

    print("Exporting CAD", flush=True)
    frame.exportStep(str(OUT / "Rev_D_Frame.step"))
    mount.exportStep(str(OUT / "Rev_D_Saddle.step"))
    for name, part in [("Frame", frame), ("Saddle", mount)]:
        part.exportStl(str(OUT / f"Rev_D_{name}.stl"), tolerance=0.045, angularTolerance=0.12)
    gauge = rounded_box(0, -4.25, 1.6, 38, 27.5, 3.2, 2.1)
    gauges = [tube(d / 2, 4.2, (x, 2.8, -0.5))
              for x, d in zip((-12, 0, 12), (6.15, 6.30, 6.45))]
    gauges += [tube(d / 2, 4.2, (x, -5, -0.5))
               for x, d in zip((-12, 0, 12), (1.7, 1.8, 1.9))]
    # Rev D: blind hex pockets for the captured M1.6 nut, 0.9 deep, over a clearance hole.
    for x, af in zip((-12, 0, 12), (3.25, 3.35, 3.45)):
        gauges += [hex_prism(x, -12.5, 2.3, af, 3.0), tube(0.9, 4.2, (x, -12.5, -0.5))]
    gauge = gauge.cut(*gauges).clean()
    gauge.exportStep(str(OUT / "Rev_D_Fit_Coupon.step"))
    gauge.exportStl(str(OUT / "Rev_D_Fit_Coupon.stl"), tolerance=0.02, angularTolerance=0.09)

    assembly = cq.Assembly(name="ESP-FLY Rev D")
    scene = trimesh.Scene()
    for name, (shape, color, _, group) in parts.items():
        rgb = [int(color[i:i+2], 16) for i in (1, 3, 5)]
        alpha = 0.31 if group == "Envelope" else 1.0
        assembly.add(shape, name=name, color=cq.Color(*(v / 255 for v in rgb), alpha))
        if group == "Envelope":
            surface = trimesh.creation.icosphere(subdivisions=4)
            surface.apply_scale([ex / 2, ey / 2, ez / 2])
            surface.apply_translation(envelope_center)
        else:
            vertices, triangles = shape.tessellate(0.28, 0.13)
            surface = trimesh.Trimesh(vertices=[v.toTuple() for v in vertices], faces=triangles)
        # glTF coordinates are Y-up and use meters.
        surface.vertices = surface.vertices[:, [0, 2, 1]] * [0.001, 0.001, -0.001]
        material = trimesh.visual.material.PBRMaterial(
            baseColorFactor=rgb + [round(alpha * 255)], metallicFactor=0.13,
            roughnessFactor=0.68, alphaMode="BLEND" if alpha < 1 else "OPAQUE",
            doubleSided=group == "Envelope",
        )
        surface.visual = trimesh.visual.TextureVisuals(material=material)
        scene.add_geometry(surface, node_name=name, geom_name=name)
    assembly.export(str(OUT / "Rev_D_Assembly.step"))
    (OUT / "Rev_D_Assembly.glb").write_bytes(scene.export(file_type="glb", include_normals=True))

    print("Running geometric checks", flush=True)
    physical = {name: data for name, data in parts.items() if data[3] != "Envelope"}
    prop_checks = {}
    frame_gaps = {}
    for name, sweep, _, _ in sweeps:
        hits = {}
        for part, (shape, *_) in physical.items():
            if part == f"{name} propeller" or part == f"{name} motor":
                continue
            volume = sweep.intersect(shape).Volume()
            if volume > 0.005:
                hits[part] = round(volume, 4)
        prop_checks[name] = hits
        frame_gaps[name] = round(sweep.distance(frame), 4)
    swept_disk_pair_overlap = {
        f"{a[0]} × {b[0]}": round(a[1].intersect(b[1]).Volume(), 4)
        for a, b in combinations(sweeps, 2)
    }

    lens = (30.4, 0, -5.0)
    # Truncated rectangular pinhole frustum; start just beyond the lens surface.
    near, far = 0.1, 250.0
    hx, vz = tan(radians(57.4 / 2)), tan(radians(44.6 / 2))
    view = cq.Workplane("YZ", origin=(lens[0] + near, lens[1], lens[2]))
    frustum = (view.rect(2 * near * hx, 2 * near * vz).workplane(offset=far - near)
               .rect(2 * far * hx, 2 * far * vz).loft().val())
    camera_hits = {}
    for name, (shape, *_) in parts.items():
        volume = frustum.intersect(shape).Volume()
        if volume > 0.005:
            camera_hits[name] = round(volume, 4)

    # Continuous trim sweep, then removal in -Z across that whole range.
    travel = 6
    installed = rounded_box(0, 0, -4.25, 28 + 2 * travel, 15, 6.7, 1.6)
    removal = rounded_box(0, 0, -24.9, 28 + 2 * travel, 15, 48, 1.6)
    removal_hits = {}
    trim_hits = {}
    for name, (shape, *_) in physical.items():
        if name.startswith(("Battery restraint", "1S LiPo", "Battery wire")):
            continue
        trim_overlap = installed.intersect(shape).Volume()
        if trim_overlap > 0.005:
            trim_hits[name] = round(trim_overlap, 4)
        if name.startswith("LiPo micro"):
            continue
        volume = removal.intersect(shape).Volume()
        if volume > 0.005:
            removal_hits[name] = round(volume, 4)

    total = sum(data[2] for data in parts.values())
    centers = {name: shape.Center().toTuple() for name, (shape, *_) in parts.items()}
    cg = [sum(data[2] * centers[name][i] for name, data in parts.items()) / total for i in range(3)]
    modeled_liters = pi * ex * ey * ez / (6 * 1e6)
    net_density = 0.77  # Illustrative lower-air-density case, g/L.
    volume_total = frame.Volume() + mount.Volume()
    gondola_bounds = cq.Compound.makeCompound([data[0] for data in physical.values()]).BoundingBox()
    size = [ex, ey, ENVELOPE_BOTTOM + ez - gondola_bounds.zmin]
    metrics = {
        "baseline": {},
        "rev_d_structure_mm3": volume_total,
        "detailed_packaging": {
            "components": len(parts),
            "total_g_excluding_helium": total,
            "gondola_g": total - parts["Helium envelope placeholder"][2],
            "cg_mm": cg,
            "envelope_center_mm": envelope_center,
            "total_size_xyz_mm": size,
            "envelope_liters": modeled_liters,
            "neutral_liters_at_example_density": total / net_density,
            "net_lift_gf_at_example_density": modeled_liters * net_density - total,
            "inferred_density_g_per_l": net_density,
            "battery_trim_range_mm": [-6, 6],
            "battery_translation_to_center_cg_x_mm": BATTERY_X + total * (ENVELOPE_X - cg[0]) / parts["1S LiPo packaging proxy"][2],
            "part_masses_g": {name: data[2] for name, data in parts.items()},
        },
        "guard_nominal_radial_gap_mm": (RING_ID - PROP_D) / 2,
        "propeller_sweep_intersection_mm3": prop_checks,
        "minimum_sweep_to_frame_mm": frame_gaps,
        "propeller_sweep_pair_intersection_mm3": swept_disk_pair_overlap,
        "camera_frustum_intersections_mm3_to_250mm": camera_hits,
        "battery_trim_intersections_mm3": trim_hits,
        "battery_removal_intersections_mm3": removal_hits,
    }
    if args.baseline:
        for filename in ("Board Housing.step", "Small Battery Holder.step"):
            shape = cq.importers.importStep(str(args.baseline / filename)).val()
            metrics["baseline"][filename] = shape.Volume()
        old = sum(metrics["baseline"].values())
        metrics["structure_volume_reduction_pct"] = 100 * (1 - volume_total / old)

    for step in ("Rev_D_Frame.step", "Rev_D_Saddle.step", "Rev_D_Assembly.step"):
        imported = cq.importers.importStep(str(OUT / step)).val()
        if not imported.isValid() or not imported.Solids():
            raise ValueError(f"STEP round trip failed: {step}")
    (OUT / "CAD_Checks.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()

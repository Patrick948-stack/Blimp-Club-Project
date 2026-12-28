"""Draw the dimensioned Rev D part drawings for the README, straight from the CAD files.

Run from the main folder:
  uv run --with cadquery python docs/readme-assets/make_drawings.py
Overall sizes are measured from the model. Hole and ring sizes match drawing sheets 3 and 5.
"""
import tempfile
import zipfile
from pathlib import Path

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepLib import BRepLib
from OCP.GCPnts import GCPnts_QuasiUniformDeflection
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape

OUT = Path(__file__).resolve().parent
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
VIEWS = dict(top=((0, 0, 1), (1, 0, 0)), side=((0, -1, 0), (1, 0, 0)), front=((1, 0, 0), (0, 1, 0)), iso=((1, -1, .8), (1, 1, 0)))


def lines(shape, view):
    """Visible edges of a part, projected flat, in millimeters."""
    n, x = VIEWS[view]
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*n), gp_Dir(*x))))
    algo.Update()
    algo.Hide()
    res, out = HLRBRep_HLRToShape(algo), []
    for c in (res.VCompound(), res.OutLineVCompound()):
        if c is None or c.IsNull(): continue
        BRepLib.BuildCurves3d_s(c)
        for e in cq.Shape.cast(c).Edges():
            q = GCPnts_QuasiUniformDeflection(BRepAdaptor_Curve(e.wrapped), .08)
            out.append([(q.Value(i).X(), q.Value(i).Y()) for i in range(1, q.NbPoints() + 1)])
    return out


class Sheet:
    def __init__(self, w, h, title):
        self.w, self.h, self.b = w, h, []
        self.title = title

    def view(self, ls, k, cx, cy, width=1.5):
        d = "".join("M" + "L".join(f"{cx + k * x:.1f} {cy - k * y:.1f}" for x, y in l) for l in ls)
        self.b.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')
        return lambda x, y: (cx + k * x, cy - k * y)

    def text(self, x, y, s, size=18, bold=False, anchor="middle", op=1, turn=None):
        r = f' transform="rotate({turn} {x:.1f} {y:.1f})"' if turn else ""
        self.b.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" fill="#fff" fill-opacity="{op}"{r}>{s}</text>')

    def thin(self, d, arrows=""):
        self.b.append(f'<path d="{d}" fill="none" stroke="#a9c4ff" stroke-width="1.2"{arrows}/>')

    def across(self, a, b, y, s):
        """Horizontal dimension between two points, drawn at height y."""
        for p in (a, b): self.thin(f"M{p[0]:.1f} {p[1] + (6 if y > p[1] else -6):.1f}V{y + (6 if y > p[1] else -6)}")
        m, g = (a[0] + b[0]) / 2, 5.2 * len(s) + 8
        self.thin(f"M{a[0]:.1f} {y}H{m - g:.1f}", ' marker-start="url(#a)"')
        self.thin(f"M{b[0]:.1f} {y}H{m + g:.1f}", ' marker-start="url(#a)"')
        self.text(m, y + 6.5, s, 19, True)

    def up(self, a, b, x, s):
        """Vertical dimension between two points, drawn at position x."""
        for p in (a, b): self.thin(f"M{p[0] + (6 if x > p[0] else -6):.1f} {p[1]:.1f}H{x + (6 if x > p[0] else -6)}")
        (t, u), m = sorted((a[1], b[1])), (a[1] + b[1]) / 2
        self.thin(f"M{x} {t:.1f}V{m - 15:.1f}", ' marker-start="url(#a)"')
        self.thin(f"M{x} {u:.1f}V{m + 15:.1f}", ' marker-start="url(#a)"')
        self.text(x, m + 6.5, s, 19, True)

    def note(self, p, q, s, sub="", anchor="start", start=None):
        dx = 8 if anchor == "start" else -8
        a = start or q  # start lets the line leave from under the text
        self.thin(f"M{a[0]:.1f} {a[1]}L{p[0]:.1f} {p[1]:.1f}", ' marker-end="url(#d)"')
        self.text(q[0] + dx, q[1] + 5, s, 18, True, anchor)
        if sub: self.text(q[0] + dx, q[1] + 27, sub, 16, False, anchor, .85)

    def save(self, name):
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img"><title>{self.title}</title><style>text{{font-family:{SANS}}}</style>'
            '<defs><linearGradient id="g" x2="1" y2="1"><stop stop-color="#2358c4"/><stop offset="1" stop-color="#14357c"/></linearGradient>'
            '<pattern id="p" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity=".06"/></pattern>'
            '<marker id="a" viewBox="0 0 10 10" refX="0" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M10 1.5L0 5L10 8.5z" fill="#a9c4ff"/></marker>'
            '<marker id="d" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6"><circle cx="5" cy="5" r="4" fill="#a9c4ff"/></marker></defs>'
            f'<rect width="{self.w}" height="{self.h}" rx="16" fill="url(#g)"/><rect width="{self.w}" height="{self.h}" rx="16" fill="url(#p)"/>{"".join(self.b)}</svg>\n')


def frame(part):
    b, s, k = part.BoundingBox(), Sheet(960, 850, "Rev D frame with dimensions in millimeters"), 2.9
    s.text(488, 66, "Rev D frame", 34, True, "start")
    s.text(488, 96, "One printed part. All sizes in millimeters.", 18, False, "start", .9)
    s.view(lines(part, "iso"), 2.55, 716, 258, 1.2)
    P = s.view(lines(part, "top"), k, 300, 312)
    s.across(P(b.xmin, b.ymax), P(b.xmax, b.ymax), 50, f"{b.xlen:.1f}")
    s.up(P(b.xmin + 40, b.ymin), P(b.xmin + 40, b.ymax), 62, f"{b.ylen:.1f}")
    s.text(300, 570, "Top", 18, op=.8)
    s.note(P(16.5, -11.65), (488, 432), "4 saddle holes, Ø1.80", "31.00 × 23.30 apart")
    P = s.view(lines(part, "side"), k, 300, 700)
    s.up(P(b.xmin, b.zmin), P(b.xmin, b.zmax), 62, f"{b.zlen:.1f}")
    s.across(P(-43, b.zmin), P(19.5, b.zmin), 803, "62.50")
    s.text(300, 836, "Side", 18, op=.8)
    P = s.view(lines(part, "front"), k, 692, 700)
    s.note(P(56.125 - 17.4 * .5, 5 + 17.4 * .866), (738, 606), "4 rings, Ø34.8 inside", start=(824, 620))
    s.note(P(-56.125, 5), (488, 518), "3 motor seats, Ø6.30", "2 at the front, 1 shared at the rear", start=(529.2, 556))
    s.across(P(-56.125, 5 - 18.7), P(56.125, 5 - 18.7), 803, "112.25")
    s.text(692, 836, "Front", 18, op=.8)
    s.save("drawing-frame")


def saddle(part):
    b, s, k = part.BoundingBox(), Sheet(960, 640, "Rev D saddle with dimensions in millimeters"), 5.6
    cz = (b.zmin + b.zmax) / 2
    s.text(488, 66, "Rev D saddle", 34, True, "start")
    s.text(488, 96, "Holds the helium envelope. All sizes in millimeters.", 18, False, "start", .9)
    s.view(lines(part, "iso"), 4.2, 716, 238 + 4.2 * cz * .87, 1.2)
    P = s.view(lines(part, "top"), k, 270, 172)
    s.across(P(-21, 12), P(21, 12), 50, "42.00")
    s.up(P(-21, -12), P(-21, 12), 92, "24.00")
    s.text(270, 288, "Top", 18, op=.8)
    P = s.view([[(x, y - cz) for x, y in l] for l in lines(part, "side")], k, 270, 450)
    s.up(P(b.xmin + 2, b.zmin - cz), P(b.xmin, b.zmax - cz), 92, f"{b.zlen:.3f}")
    s.across(P(-14.5, b.zmin - cz), P(16.5, b.zmin - cz), 582, "31.00")
    s.text(270, 618, "Side", 18, op=.8)
    P = s.view([[(x, y - cz) for x, y in l] for l in lines(part, "front")], k, 600, 450)
    s.across(P(b.ymin, b.zmin - cz), P(b.ymax, b.zmin - cz), 582, f"{b.ylen:.2f}")
    s.text(600, 618, "Front", 18, op=.8)
    s.note(P(11.65, b.zmin - cz + 1.6), (706, 500), "4 nut pockets", "hex, 3.35 across, 0.90 deep")
    s.save("drawing-saddle")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d, zipfile.ZipFile("hardware/rev-d/Rev_D_STEP_Files.zip") as z:
        z.extractall(d)
        load = lambda n: cq.importers.importStep(str(next(Path(d).rglob(n)))).val()
        frame(load("Rev_D_Frame.step"))
        saddle(load("Rev_D_Saddle.step"))

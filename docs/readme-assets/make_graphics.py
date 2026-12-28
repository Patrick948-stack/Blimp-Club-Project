"""Draw the README graphics from the recorded test data. No packages needed.

Run from the main folder:  python3 docs/readme-assets/make_graphics.py
Each graphic is written twice, once for GitHub's dark theme and once for light.
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SIM = ROOT / "sim/results"
VER = ROOT / "hardware/rev-d/verification"
W = 960
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
THEMES = {
    "dark": dict(card="#17181b", ink="#f2f2f3", mute="#a3a4a9", line="#36373c", off="#2a2b2f", mid="#7d7e84", hit="#ff6257", body="#d5d5d8", ghost="#6b6c72"),
    "light": dict(card="#f4f4f5", ink="#1c1c1e", mute="#5f6066", line="#d3d3d7", off="#e1e1e4", mid="#8d8e94", hit="#d3281c", body="#48494e", ghost="#a5a6ab"),
}


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def page(name, h, title, draw):
    for theme, c in THEMES.items():
        css, body = draw(c)
        (OUT / f"{name}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img"><title>{title}</title>'
            f"<style>text{{font-family:{SANS};font-size:18px;fill:{c['mute']}}}.i{{fill:{c['ink']}}}.b{{font-weight:650}}{css}"
            "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
            f'<rect width="{W}" height="{h}" rx="16" fill="{c["card"]}"/>{body}</svg>\n')


def text(x, y, s, cls="", size=None, anchor=None):
    extra = (f' style="font-size:{size}px"' if size else "") + (f' text-anchor="{anchor}"' if anchor else "")
    return f'<text x="{x}" y="{y}" class="{cls}"{extra}>{s}</text>'


# 1. Hero: both flights replayed from the simulator's own log, side view, to scale.
SCALE, X0, Y0, LOOP = 150, 70, 326, 13.0
sx = lambda x: X0 + SCALE * x
sy = lambda z: Y0 - SCALE * (z - 2.0)


def flight(name, stop=None):
    p = [(float(r["t"]), sx(float(r["x"])), sy(float(r["z"])), -57.2958 * float(r["pitch_rad"])) for r in rows(SIM / f"path_single_{name}.csv")]
    return [q for q in p if stop is None or q[0] <= stop]


def contact_time():
    """First moment the envelope outline reaches the balloon, both taken from the simulator scene."""
    for r in rows(SIM / "path_single_proposed.csv"):
        dx, dy, dz = float(r["x"]) - 3.5, float(r["y"]), float(r["z"]) - 2.0
        if (dx / (.31 + .275)) ** 2 + (dy / (.275 + .275)) ** 2 + (dz / (.215 + .275)) ** 2 <= 1:
            return float(r["t"])


def hero(c):
    hit = contact_time()
    css, body = "", ""
    ax = sy(2.0) + 41
    body += "".join(f'<line x1="{sx(m):.0f}" y1="418" x2="{sx(m):.0f}" y2="426" stroke="{c["line"]}" stroke-width="2"/>' for m in range(6))
    body += f'<line x1="{sx(0)}" y1="426" x2="{sx(5.5):.0f}" y2="426" stroke="{c["line"]}" stroke-width="2"/>'
    body += "".join(text(f"{sx(m):.0f}", 450, f"{m} m", size=16, anchor="middle") for m in range(6))
    body += text(48, 98, "ESP-FLY", "i", 72).replace("font-size:72px", "font-size:72px;font-weight:700;letter-spacing:-3px")
    body += text(52, 134, "Autonomous racing blimp", size=23) + text(52, 162, "Two simulated flights, side view, to scale", size=16)
    body += f'<line x1="{sx(3.5)}" y1="{ax}" x2="{sx(3.5)}" y2="426" stroke="{c["mid"]}" stroke-width="1.5"/>'
    for name, stop in (("delivered", None), ("proposed", hit)):
        p = flight(name, stop)
        new = name == "proposed"
        d = "M" + "L".join(f"{x:.1f} {y:.1f}" for _, x, y, _ in p)
        dist = [0]
        for a, b in zip(p, p[1:]):
            dist.append(dist[-1] + ((b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2) ** .5)
        L = dist[-1]
        body += f'<path d="{d}" fill="none" stroke="{c["line"]}" stroke-width="2" stroke-dasharray="3 7"/>'
        body += f'<path class="t{name[0]}" d="{d}" fill="none" stroke="{c["ink"] if new else c["ghost"]}" stroke-width="3" stroke-dasharray="{L:.0f} {L + 9:.0f}"/>'
        k, tr = [], []
        idx = list(range(0, len(p), 4)) + ([len(p) - 1] if (len(p) - 1) % 4 else [])
        for i in idx:
            t, x, y, a = p[i]
            pc = 100 * t / LOOP
            k.append(f"{pc:.2f}%{{transform:translate({x:.1f}px,{y:.1f}px) rotate({a:.1f}deg)}}")
            tr.append(f"{pc:.2f}%{{stroke-dashoffset:{L - dist[i]:.1f}}}")
        end = f"translate({p[-1][1]:.1f}px,{p[-1][2]:.1f}px) rotate({p[-1][3]:.1f}deg)"
        css += f"@keyframes f{name[0]}{{{''.join(k)}100%{{transform:{end}}}}}@keyframes l{name[0]}{{{''.join(tr)}100%{{stroke-dashoffset:0}}}}"
        css += f".f{name[0]}{{transform:{end};animation:f{name[0]} {LOOP}s linear infinite}}.t{name[0]}{{animation:l{name[0]} {LOOP}s linear infinite}}"
    b = 100 * hit / LOOP
    css += f"@keyframes on{{0%,{b:.2f}%{{opacity:0}}{b + .8:.2f}%,100%{{opacity:1}}}}.on{{animation:on {LOOP}s linear infinite}}"
    css += f"@keyframes ring{{0%,{b:.2f}%{{r:41px;opacity:0}}{b + .1:.2f}%{{r:41px;opacity:.9}}{b + 9:.2f}%,100%{{r:92px;opacity:0}}}}.ring{{opacity:0;animation:ring {LOOP}s ease-out infinite}}"
    body += f'<circle class="ring" cx="{sx(3.5)}" cy="{sy(2.0)}" r="41" fill="none" stroke="{c["hit"]}" stroke-width="3"/>'
    body += f'<circle cx="{sx(3.5)}" cy="{sy(2.0)}" r="{.275 * SCALE:.1f}" fill="{c["hit"]}"/>'

    def blimp(cls, fill, stroke):
        return (f'<g class="{cls}"><path d="M-8 28v8M8 28v8" stroke="{stroke}" stroke-width="2"/><rect x="-13" y="34" width="26" height="6" rx="2" fill="{stroke}"/>'
                f'<ellipse rx="{.31 * SCALE:.1f}" ry="{.215 * SCALE:.1f}" fill="{fill}"/><path d="M-46 0Q0 13 46 0M-46 0Q0-13 46 0" fill="none" stroke="{c["card"]}" stroke-opacity=".28" stroke-width="1.5"/></g>')
    body += blimp("fd", c["ghost"], c["ghost"]) + blimp("fp", c["body"], c["mid"])
    body += text(930, 214, "Current code", "b", anchor="end") + text(930, 238, "climbs over the balloon", anchor="end")
    body += f'<g class="on">{text(656, 322, "Proposed fix", "i b")}{text(656, 346, f"contact at {hit:.1f} s", "i")}</g>'
    return css, body


# 2. Which code change did the work: one cell per simulated flight.
def contacts(c):
    names = [("delivered", "Current code"), ("pitch_fix_only", "+ steer down as well as up"), ("no_commit", "+ gentler turns and speed"), ("proposed", "+ keep going until contact")]
    data = defaultdict(list)
    for r in rows(SIM / "single.csv"):
        data[r["controller"]].append(bool(r["first_contact_s"]))
    css = f"@keyframes p{{from{{fill:{c['off']}}}}}.h{{animation:p .5s ease-out backwards}}"
    body = text(32, 46, "Simulated flights that touched the balloon", "i b", 22)
    for i, (key, label) in enumerate(names):
        y, got = 74 + i * 48, data[key]
        body += text(32, y + 23, label, "i b" if key == "proposed" else "")
        for j, ok in enumerate(got):
            at = f' class="h" style="animation-delay:{.5 + j * .06:.2f}s"' if ok else ""
            body += f'<rect x="{296 + j * 20.6:.1f}" y="{y}" width="16" height="32" rx="3" fill="{c["hit"] if ok else c["off"]}"{at}/>'
        body += text(930, y + 23, f"{sum(got)} of {len(got)}", "i b" if sum(got) else "", anchor="end")
    return css, body


# 3. Rev D against Rev C, including what got worse. Values: Engineering_Report.md, section 3.
FRAME = [("Front arm bending", .566, .240, "mm", -1), ("Worst-case propeller gap", .257, .391, "mm", 1), ("Rear propeller gap", 1.45, 1.90, "mm", 1),
         ("Front ring knock", .302, .263, "mm", -1), ("Printed weight", 12.63, 12.75, "g", -1), ("Saddle bending, uneven load", .280, .312, "mm", -1)]


def frame(c):
    body = text(32, 46, "Rev D compared with Rev C", "i b", 22)
    mid, unit = 500, 3.7
    body += text(mid - 12, 80, "worse", size=16, anchor="end") + text(mid + 12, 80, "better", size=16)
    css = "@keyframes g{from{transform:scaleX(0)}}.g{animation:g .9s cubic-bezier(.2,.8,.2,1) backwards .3s}"
    for i, (label, a, b, u, sign) in enumerate(FRAME):
        y, pct = 94 + i * 42, sign * 100 * (b - a) / a
        w = max(abs(pct) * unit, 3)
        body += text(32, y + 21, label, "i")
        x = mid if pct > 0 else mid - w
        body += f'<rect class="g" style="transform-origin:{mid}px 0" x="{x:.1f}" y="{y}" width="{w:.1f}" height="28" rx="3" fill="{c["body"] if pct > 0 else c["mid"]}"/>'
        body += text(f"{(mid + w + 10) if pct > 0 else mid + 12:.0f}", y + 20, f"{abs(pct):.0f}%", "i b")
        n = 3 if u == "mm" and a < 1 else 2
        body += text(930, y + 20, f"{a:.{n}f} to {b:.{n}f} {u}", size=16, anchor="end")
    body += f'<line x1="{mid}" y1="66" x2="{mid}" y2="342" stroke="{c["mid"]}" stroke-width="1.5"/>'
    return css, body


# 4. The test that catches a planted bug.
def bug(c):
    body = text(32, 46, "A test is only useful if broken code fails it", "i b", 22)
    for i, (f, label, sub) in enumerate((("proposed", "Proposed fix", ""), ("reversed", "Same code, steering", "reversed on purpose"))):
        d = defaultdict(list)
        for r in rows(SIM / f"height_sweep_{f}.csv"):
            d[float(r["balloon_dz"])].append(int(r["contact"]))
        y = 74 + i * 66
        body += text(32, y + (32 if not sub else 22), label, "i b" if not i else "") + (text(32, y + 44, sub) if sub else "")
        for j, k in enumerate(sorted(d)):
            n, m = sum(d[k]), len(d[k])
            x = 250 + j * 76
            body += f'<rect x="{x}" y="{y}" width="68" height="50" rx="5" fill="{c["body"] if n else c["off"]}"/>'
            body += f'<text x="{x + 34}" y="{y + 32}" text-anchor="middle" style="fill:{c["card"] if n else c["mute"]};font-weight:650">{n}/{m}</text>'
            if i:
                body += text(x + 34, y + 76, f"{k:+.1f}" if k else "0", size=16, anchor="middle")
    body += text(250, 246, "Balloon height compared with the blimp, in meters", size=16)
    return "", body


# 5. Scorecard: what is verified and what still needs real hardware.
def score(c):
    got, todo, order = defaultdict(int), defaultdict(int), []
    for r in rows(VER / "SCORECARD.csv"):
        k = r["Category"]
        order += [k] if k not in order else []
        (got if r["Status"] == "Verified" else todo)[k] += int(r["Points"])
    a, b = sum(got.values()), sum(todo.values())
    body = text(32, 46, f"{a} of {a + b} points earned", "i b", 22)
    body += f'<rect x="530" y="32" width="16" height="16" rx="3" fill="{c["body"]}"/>' + text(554, 46, "checked by computer", size=16)
    body += f'<rect x="764" y="33" width="14" height="14" rx="3" fill="none" stroke="{c["mid"]}" stroke-width="2"/>' + text(788, 46, "needs a real part", size=16)
    for i, k in enumerate(order):
        y = 72 + i * 38
        body += text(32, y + 19, k, "i")
        for j in range(got[k] + todo[k]):
            x = 270 + j * 23
            body += (f'<rect x="{x}" y="{y}" width="18" height="26" rx="3" fill="{c["body"]}"/>' if j < got[k] else
                     f'<rect x="{x + 1}" y="{y + 1}" width="16" height="24" rx="3" fill="none" stroke="{c["mid"]}" stroke-width="2"/>')
        body += text(930, y + 19, f"{got[k]} of {got[k] + todo[k]}", anchor="end")
    score.h = 72 + len(order) * 38 + 16
    return "", body


if __name__ == "__main__":
    page("hero", 470, "Two simulated flights. The current code climbs over a red balloon. The proposed fix flies into it.", hero)
    page("contacts", 278, "Simulated balloon contacts for four versions of the code", contacts)
    page("frame", 362, "Rev D compared with Rev C", frame)
    page("bug-test", 266, "The height test passes the fix and fails the planted bug", bug)
    score(THEMES["dark"])
    page("score", score.h, "Project scorecard by category", score)
    print("contact at", contact_time(), "s")

"""Draw the README graphics from the recorded test data. No packages needed.

Run from the main folder:  python3 docs/readme-assets/make_graphics.py
Each graphic is written twice, once for GitHub's dark theme and once for light.
"""
import csv
import json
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


# 1. Replays: the proposed fix under conditions meant to break it. Side view, from logged simulator flights.
SKY = {"high": ("#3b2a63", "#8a5a86"), "blind": ("#0a0c12", "#232a3a"), "weak": ("#5a3416", "#b4713a"), "light": ("#0d4a54", "#3b8a8c"), "reverse": ("#3a1420", "#8c2f3a")}


def replay(key, title, note, win, loop=12.0):
    d = json.loads((OUT / "replays.json").read_text())[key]
    hit, zb = d["contact"], d["balloon"]
    p = [q for q in d["path"] if q[0] <= (hit or 99) and q[1] < 5.9 and q[2] < 3.75]
    S, h = 150, 400
    X, Y = lambda x: 80 + S * x, lambda z: 268 - S * (z - 2)
    end, (c0, c1) = p[-1][0], SKY[key]
    pose = lambda q: f"translate({X(q[1]):.1f}px,{Y(q[2]):.1f}px) rotate({-57.3 * q[3]:.1f}deg)"
    pc = lambda t: 100 * t / loop
    kf = "".join(f"{pc(q[0]):.2f}%{{transform:{pose(q)}}}" for q in p)
    line = "M" + "L".join(f"{X(q[1]):.1f} {Y(q[2]):.1f}" for q in p)
    e = pc(end)
    css = f"text{{font-family:{SANS}}}.b{{transform:{pose(p[-1])};animation:f {loop}s linear infinite}}@keyframes f{{{kf}100%{{transform:{pose(p[-1])}}}}}"
    css += f".r{{animation:r {loop}s linear infinite}}@keyframes r{{0%,{e:.1f}%{{opacity:0}}{e + 1:.1f}%,100%{{opacity:1}}}}"
    css += f".w{{opacity:0;animation:w {loop}s ease-out infinite}}@keyframes w{{0%,{e:.1f}%{{opacity:0;r:41px}}{e + .1:.1f}%{{opacity:.9;r:41px}}{e + 9:.1f}%,100%{{opacity:0;r:100px}}}}"
    extra = ""
    if key == "blind":
        css += f".n{{opacity:0;animation:n {loop}s linear infinite}}@keyframes n{{0%,{pc(1):.1f}%{{opacity:0}}{pc(1) + .1:.1f}%,{pc(3):.1f}%{{opacity:1}}{pc(3) + .1:.1f}%,100%{{opacity:0}}}}"
        extra = f'<g class="n"><rect x="0" y="0" width="{W}" height="{h}" rx="16" fill="#000" opacity=".55"/><text x="{W - 40}" y="100" text-anchor="end" fill="#fff" font-size="22">camera off</text></g>'
    bx, by = X(3.5), Y(zb)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img"><title>{title}. {win}</title>
<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><linearGradient id="s" x2="0" y2="1"><stop stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>
<linearGradient id="m" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".45" stop-color="#b9bfca"/><stop offset=".55" stop-color="#7f8794"/><stop offset="1" stop-color="#d9dde4"/></linearGradient>
<radialGradient id="k" cx=".36" cy=".3" r=".8"><stop stop-color="#ffb3ab"/><stop offset=".25" stop-color="#ff5a4d"/><stop offset="1" stop-color="#b81d12"/></radialGradient></defs>
<rect width="{W}" height="{h}" rx="16" fill="url(#s)"/>
<text x="40" y="58" fill="#fff" font-size="30" font-weight="700">{title}</text><text x="40" y="88" fill="#fff" fill-opacity=".75" font-size="19">{note}</text>
<path d="{line}" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>
<path d="M{bx} {by + 41}V{h}" stroke="#fff" stroke-opacity=".7" stroke-width="1.5"/>{f'<circle class="w" cx="{bx}" cy="{by}" r="41" fill="none" stroke="#fff" stroke-width="3"/>' if hit else ""}
<path d="M{bx - 6} {by + 48}l6 -9l6 9z" fill="#b81d12"/><circle cx="{bx}" cy="{by}" r="41" fill="url(#k)"/>{extra}
<g class="b"><path d="M-8 28v8M8 28v8" stroke="#fff" stroke-width="2"/><rect x="-14" y="34" width="28" height="6" rx="2" fill="#fff"/><ellipse rx="46.5" ry="32" fill="url(#m)"/><path d="M-46 0Q0 16 46 0M-46 0Q0-16 46 0M-46 0Q0 40 46 0M-46 0Q0-40 46 0" fill="none" stroke="#39404d" stroke-opacity=".3"/></g>
<text class="r" x="40" y="{h - 32}" fill="#fff" font-size="26" font-weight="700">{win}</text></svg>
'''
    (OUT / f"replay-{key}.svg").write_text(svg)


# 2. Which code change did the work: one balloon per simulated flight.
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
            x, f = 305 + j * 20.6, c["hit"] if ok else c["off"]
            body += f'<g fill="{f}"{at}><circle cx="{x:.1f}" cy="{y + 13}" r="8.6"/><path d="M{x - 3:.1f} {y + 25}l3 -4l3 4z"/><path d="M{x:.1f} {y + 24}v9" stroke="{c["mid"]}" stroke-opacity=".6"/></g>'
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
    replay("high", "Raise the balloon", "0.4 m higher than the blimp", "It climbs and hits at 5.2 s")
    replay("blind", "Cover the camera", "No picture from 1 to 3 seconds", "It recovers and hits at 5.3 s")
    replay("weak", "Weaken the motors", "Only 60% of the expected push", "Slower, but it hits at 6.7 s")
    replay("light", "Add 6 g of lift", "The blimp keeps floating up", "It misses. This one is not solved yet")
    replay("reverse", "Reverse the steering", "Balloon 0.3 m high, up and down swapped", "It misses, so the test caught the bug")
    page("contacts", 278, "Simulated balloon contacts for four versions of the code", contacts)
    page("frame", 362, "Rev D compared with Rev C", frame)
    page("bug-test", 266, "The height test passes the fix and fails the planted bug", bug)
    score(THEMES["dark"])
    page("score", score.h, "Project scorecard by category", score)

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


# 0. Picture guides for newcomers: how big it is, how it flies, what the bug was.
DEFS = """<defs><linearGradient id="m" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".45" stop-color="#b9bfca"/><stop offset=".55" stop-color="#7f8794"/><stop offset="1" stop-color="#d9dde4"/></linearGradient>
<radialGradient id="k" cx=".36" cy=".3" r=".8"><stop stop-color="#ffb3ab"/><stop offset=".25" stop-color="#ff5a4d"/><stop offset="1" stop-color="#b81d12"/></radialGradient>
<marker id="a" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#fff"/></marker>{}</defs>"""


def t(x, y, s, size=20, bold=False, op=1, anchor="start"):
    return f'<text x="{x}" y="{y}" fill="#fff" fill-opacity="{op}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{s}</text>'


def sky(i, a, b):
    return f'<linearGradient id="s{i}" x2="0" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'


def blimp(x, y, k=1.0, turn=0, cls=""):
    return (f'<g transform="translate({x} {y}) rotate({turn}) scale({k})"><g class="{cls}"><path d="M-8 28v8M8 28v8" stroke="#fff" stroke-width="2"/><rect x="-14" y="34" width="28" height="6" rx="2" fill="#fff"/><ellipse rx="46.5" ry="32" fill="url(#m)"/>'
            '<path d="M-46 0Q0 16 46 0M-46 0Q0-16 46 0M-46 0Q0 40 46 0M-46 0Q0-40 46 0" fill="none" stroke="#39404d" stroke-opacity=".3"/></g></g>')


def target(x, y, r, floor):
    return (f'<path d="M{x} {y + r}V{floor}" stroke="#fff" stroke-opacity=".7" stroke-width="1.5"/><path d="M{x - .15 * r:.1f} {y + 1.17 * r:.1f}l{.15 * r:.1f} {-.22 * r:.1f}l{.15 * r:.1f} {.22 * r:.1f}z" fill="#b81d12"/><circle cx="{x}" cy="{y}" r="{r}" fill="url(#k)"/>')


def brackets(x, y, r, c="#fff"):
    return "".join(f'<path d="M{x + a * r} {y + b * (r - 11)}V{y + b * r}H{x + a * (r - 11)}" fill="none" stroke="{c}" stroke-width="2.5"/>' for a in (-1, 1) for b in (-1, 1))


def guide(name, h, title, defs, body):
    css = "@keyframes bob{50%{transform:translateY(-5px)}}.bob{animation:bob 4s ease-in-out infinite}@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img"><title>{title}</title><style>text{{font-family:{SANS}}}{css}</style>{DEFS.format(defs)}{body}</svg>\n')


def size():
    k, cx, cy = .8, 372, 208                      # pixels per millimeter, envelope center
    rx, ry = 310 * k, 215 * k
    g = (OUT / "gondola-side.txt").read_text()
    b = f'<rect width="{W}" height="500" rx="16" fill="url(#s0)"/>'
    b += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#m)"/>'
    b += "".join(f'<path d="M{cx - rx} {cy}Q{cx} {cy + q} {cx + rx} {cy}" fill="none" stroke="#39404d" stroke-opacity=".22" stroke-width="1.5"/>' for q in (-215, -140, -60, 60, 140, 215))
    gy = cy + ry + 36.5 * k                         # the pads touch the envelope
    b += f'<g transform="translate({cx + 6 * k} {gy}) scale({k})"><path d="{g}" fill="none" stroke="#fff" stroke-width="1.1" stroke-linejoin="round"/></g>'
    b += t(cx, cy - 4, "Helium envelope", 24, True, anchor="middle").replace('fill="#fff"', 'fill="#1f2632"') + t(cx, cy + 24, "holds it up", 18, anchor="middle").replace('fill="#fff"', 'fill="#1f2632"')
    b += f'<path d="M{cx + 40} {gy + 2}H{cx + 92}" stroke="#fff" stroke-width="1.5"/>' + t(cx + 102, gy + 2, "The robot", 24, True) + t(cx + 102, gy + 27, "camera, brain, battery, 4 motors", 18, op=.85)
    b += f'<path d="M{cx - rx + 5} 478H{cx + rx - 5}" stroke="#fff" stroke-width="1.8" marker-start="url(#a)" marker-end="url(#a)"/><rect x="{cx - 42}" y="464" width="84" height="28" fill="#6d84ad"/>' + t(cx, 485, "62 cm", 21, True, anchor="middle")
    base = cy + ry - 52
    px, py = 742, base - 151 * k
    b += f'<rect x="{px}" y="{py:.0f}" width="{73 * k:.0f}" height="{151 * k:.0f}" rx="9" fill="#1b2130" stroke="#fff" stroke-width="2"/><rect x="{px + 21}" y="{py + 7:.0f}" width="17" height="4" rx="2" fill="#fff" fill-opacity=".6"/>' + t(px + 29, base + 26, "a phone", 18, anchor="middle")
    b += f'<path d="M868 {base}c-14 0-18-12-18-21c0-14 8-26 18-26s18 12 18 26c0 9-4 21-18 21z" fill="#f3e3cf"/>' + t(868, base + 26, "an egg", 18, anchor="middle")
    b += t(708, 72, "About 60 g", 34, True) + t(708, 102, "without the helium,", 18, op=.9) + t(708, 126, "roughly one large egg", 18, op=.9)
    guide("size", 500, "The blimp next to a phone and an egg, drawn to the same scale. The envelope is 62 cm long and the whole craft weighs about 60 grams without helium", sky(0, "#3f5a8c", "#8ea3c4"), b)


def steps():
    cards = [("1", "Search", "Look for a balloon", ("#26324c", "#4d628c")), ("2", "Track", "Steer to keep it centered", ("#3b2a63", "#8a5a86")),
             ("3", "Commit", "It looks big? Keep going 2 more seconds", ("#8f2219", "#e8584b")), ("4", "Turn", "Now face the next balloon", ("#0d4a54", "#3b8a8c"))]
    b, d = "", ""
    for i, (n, name, note, (c0, c1)) in enumerate(cards):
        x, y = (i % 2) * 488, (i // 2) * 318
        d += sky(i, c0, c1) + f'<clipPath id="c{i}"><rect width="472" height="302" rx="16"/></clipPath>'
        b += f'<g transform="translate({x} {y})"><g clip-path="url(#c{i})"><rect width="472" height="302" fill="url(#s{i})"/>'
        if i == 0:
            b += '<path d="M168 188L452 96V262z" fill="#fff" fill-opacity=".10"/>' + blimp(150, 150, 1.05, cls="bob") + t(352, 194, "?", 56, True, .85, "middle")
        if i == 1:
            b += '<path d="M130 191L352 138V218z" fill="#fff" fill-opacity=".16"/>' + target(368, 178, 32, 302) + brackets(368, 178, 46) + blimp(112, 154, .95, cls="bob")
        if i == 2:
            b += target(336, 188, 62, 302) + blimp(180, 148, 1.6) + "".join(f'<path d="M{44 - 12 * (j % 2)} {130 + j * 22}h{34 + 12 * (j % 2)}" stroke="#fff" stroke-opacity=".6" stroke-width="3" stroke-linecap="round"/>' for j in range(3))
            b += f'<rect x="376" y="22" width="76" height="30" rx="15" fill="#fff"/><text x="414" y="43" fill="#b3261b" font-size="17" font-weight="700" text-anchor="middle">my fix</text>'
        if i == 3:
            b += target(92, 212, 34, 302) + target(396, 156, 24, 302) + blimp(182, 158, .95) + '<path d="M236 128Q292 84 352 128" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round" marker-end="url(#a)"/>'
        b += t(26, 48, f"{n}. {name}", 28, True) + t(26, 77, note, 20, op=.92) + "</g></g>"
    guide("steps", 620, "How the blimp flies in four steps: search, track, commit and turn", d, b)


def bug_picture():
    d = sky(0, "#1b2740", "#33476b") + sky(1, "#4a4d56", "#6d717c") + sky(2, "#8f2219", "#e8584b")
    d += "".join(f'<clipPath id="c{i}"><rect width="296" height="330" rx="16"/></clipPath>' for i in range(3))
    b = ""
    for i in range(3):
        x = i * 332
        b += f'<g transform="translate({x} 0)"><g clip-path="url(#c{i})"><rect width="296" height="330" fill="url(#s{i})"/>'
        if i == 0:
            b += t(22, 42, "The camera sees this", 22, True) + '<rect x="28" y="84" width="240" height="180" rx="8" fill="#000" fill-opacity=".35" stroke="#fff" stroke-width="2"/><path d="M148 162v24M136 174h24" stroke="#fff" stroke-width="2"/><circle cx="148" cy="228" r="23" fill="url(#k)"/>' + brackets(148, 228, 31)
            b += t(148, 298, "The balloon is too low", 19, op=.95, anchor="middle")
        else:
            up = i == 1
            b += t(22, 42, "Old code" if up else "My fix", 22, True) + t(22, 68, "always pushes up" if up else "pushes down when it should", 18, op=.92)
            b += target(238, 246, 26, 330)
            b += blimp(104, 150 if up else 178, .95) + (f'<path d="M104 104V84" stroke="#fff" stroke-width="4" marker-end="url(#a)"/><path d="M160 136Q210 122 262 96" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round" marker-end="url(#a)"/>' if up else
                 '<path d="M104 228V252" stroke="#fff" stroke-width="4" marker-end="url(#a)"/><path d="M158 184Q184 192 204 218" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="2 8" stroke-linecap="round" marker-end="url(#a)"/>')
            b += t(22, 306, "It sails over the top" if up else "It lines up", 19, True)
        b += "</g></g>"
    guide("bug", 330, "The camera sees the balloon below center. The old code pushes up and sails over it. The fix pushes down and lines up", d, b)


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
    names = [("delivered", "Original code"), ("pitch_fix_only", "+ steer down as well as up"), ("no_commit", "+ gentler turns and speed"), ("proposed", "+ keep going until contact")]
    data = defaultdict(list)
    for r in rows(SIM / "single.csv"):
        data[r["controller"]].append(bool(r["first_contact_s"]))
    css = f"@keyframes p{{from{{fill:{c['off']}}}}}.h{{animation:p .5s ease-out backwards}}"
    body = text(32, 46, "Each balloon is one simulated flight", "i b", 22) + text(930, 46, "red = it touched the target", size=16, anchor="end")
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
FRAME = [("Front arm bending", .566, .240, "mm", -1), ("Propeller gap, worst case", .257, .391, "mm", 1), ("Propeller gap at the rear", 1.45, 1.90, "mm", 1),
         ("Bend when a ring is bumped", .302, .263, "mm", -1), ("Printed weight", 12.63, 12.75, "g", -1), ("Saddle bending", .280, .312, "mm", -1)]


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
    size()
    steps()
    bug_picture()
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

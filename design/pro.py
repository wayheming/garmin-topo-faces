"""Detailed analog faces in the style of the user's references, 416x416.
Run: python3 pro.py -> pro.png"""
import math, pathlib, subprocess
from gen import C, icon

HERE = pathlib.Path(__file__).resolve().parent
BG = sorted((HERE / "../codex/bg").glob("*.png"))


def pt(r, a):
    """Clock degrees: 0 = 12 o'clock, clockwise."""
    return C + r * math.sin(math.radians(a)), C - r * math.cos(math.radians(a))


def t(r, a, s, size, fill="#fff", font="T", weight=600, rot=None):
    x, y = pt(r, a)
    if rot is None:  # tangential, flipped in the lower half so it stays readable
        rot = a - 180 if 90 < a % 360 < 270 else a
    return text(x, y, s, size, fill, font, weight, rot)


def text(x, y, s, size, fill="#fff", font="T", weight=600, rot=0):
    turn = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="middle" dominant-baseline="central"{turn}>{s}</text>')


def tick(r0, r1, a, color, w):
    (x0, y0), (x1, y1) = pt(r0, a), pt(r1, a)
    return f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{color}" stroke-width="{w}"/>'


def arc(r, a0, a1, color, w, cap="round", extra=""):
    (x0, y0), (x1, y1) = pt(r, a0), pt(r, a1)
    return (f'<path d="M{x0:.2f} {y0:.2f}A{r} {r} 0 {int(abs(a1 - a0) > 180)} 1 {x1:.2f} {y1:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="{cap}" {extra}/>')


def mix(stops, q):
    i = min(int(q * (len(stops) - 1)), len(stops) - 2)
    f = q * (len(stops) - 1) - i
    a, b = (bytes.fromhex(c[1:]) for c in stops[i:i + 2])
    return "#" + "".join(f"{round(x + (y - x) * f):02X}" for x, y in zip(a, b))


def gradient_arc(r, a0, a1, stops, frac, w):
    """Short solid segments: exactly what drawArc can do on the watch."""
    n = 36
    step = (a1 - a0) / n
    s = arc(r, a0, a1, "#1D1D20", w + 2)
    for i in range(n):
        q = (i + .5) / n
        s += arc(r, a0 + i * step, a0 + (i + 1) * step + .4, mix(stops, q), w, "butt",
                 "" if q <= frac else 'opacity=".28"')
    for a, q in ((a0, 0), (a1, 1)):
        x, y = pt(r, a)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{w / 2}" fill="{mix(stops, q)}" opacity="{1 if q <= frac else .28}"/>'
    return s


def dial(bg, grid, numeral, ticks=True):
    s = '<circle cx="208" cy="208" r="208" fill="#0B0B0D"/>'
    if bg:
        s += f'<image href="{bg}" x="47" y="47" width="322" height="322" filter="url(#lift)"/>'
        grid = "none"
    for r in range(28, 141, 22):
        s += f'<circle cx="208" cy="208" r="{r}" fill="none" stroke="{grid}" stroke-width="1"/>'
    s += "".join(tick(28, 160, a, grid, 1) for a in range(0, 360, 10))
    # bezel: 240 hairlines, brighter every 5 minutes
    s += '<circle cx="208" cy="208" r="185" fill="none" stroke="#141417" stroke-width="46"/>'
    for i in range(240 if ticks else 0):
        a = i * 1.5
        if i % 20 == 0:
            s += tick(196, 207, a, "#FFFFFF", 3)
        else:
            s += tick(200, 207, a, "#8E8E93" if i % 4 == 0 else "#55555A", 1.6 if i % 4 == 0 else 1)
    for h in range(1, 13):
        s += t(178, h * 30, h, 25, numeral, "M", 400)
    s += '<circle cx="208" cy="208" r="161" fill="none" stroke="#2A2A2E" stroke-width="1.5"/>'
    return s


def well(x, y, r, rim="#2B2B30"):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#well)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{rim}" stroke-width="1.5"/>'
            + arc_at(x, y, r - 4, 210, 510, "#FFFFFF22"))


def arc_at(x, y, r, a0, a1, color):
    x0, y0 = x + r * math.sin(math.radians(a0)), y - r * math.cos(math.radians(a0))
    x1, y1 = x + r * math.sin(math.radians(a1)), y - r * math.cos(math.radians(a1))
    return f'<path d="M{x0:.1f} {y0:.1f}A{r} {r} 0 1 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{color}" stroke-width="1" stroke-dasharray="2 4"/>'


def hands(second, body="#FFFFFF"):
    def hand(a, length, w):
        return (f'<g transform="rotate({a} 208 208)">'
                f'<rect x="{C - 3}" y="{C - 34}" width="6" height="34" fill="{body}"/>'
                f'<rect x="{C - w / 2}" y="{C - length}" width="{w}" height="{length - 28}" rx="{w / 2}" fill="{body}" stroke="#000" stroke-width="2"/>'
                f'<rect x="{C - w / 2 + 4}" y="{C - length + 7}" width="{w - 8}" height="{(length - 28) * .7}" rx="{(w - 8) / 2}" fill="#101012"/></g>')
    s = f'<g filter="url(#shadow)">{hand(317.5, 112, 17)}{hand(52 + 158, 160, 14)}'
    s += (f'<g transform="rotate(128 208 208)"><rect x="{C - 1.3}" y="{C - 182}" width="2.6" height="220" fill="{second}"/>'
          f'<rect x="{C - 4}" y="{C - 66}" width="8" height="46" rx="4" fill="{second}"/></g></g>')
    return s + f'<circle cx="208" cy="208" r="10" fill="{second}"/><circle cx="208" cy="208" r="4" fill="#000"/>'


def battery(r, a, color):
    x, y = pt(r, a)
    return f'<g transform="translate({x:.1f} {y:.1f})"><rect x="-4" y="-8" width="8" height="17" rx="2" fill="{color}"/><rect x="-2" y="-11" width="4" height="3" fill="{color}"/></g>'


def heart(r, a, color):
    x, y = pt(r, a)
    return f'<path transform="translate({x:.1f} {y:.1f})" d="M0 7C-12-1-8-10 0-4C8-10 12-1 0 7z" fill="{color}"/>'


def bolt(r, a, color):
    x, y = pt(r, a)
    return f'<path transform="translate({x:.1f} {y:.1f})" d="M2-10L-7 2H-1L-3 10L7-3H1z" fill="{color}"/>'


def rim_icon(kind, r, a, color):
    x, y = pt(r, a)
    return icon(kind, x, y, color, .78)


def arcs(palette, labels):
    """Four data arcs, each with its value written into the ring."""
    steps, batt, energy, pulse = palette
    s = gradient_arc(147, 311, 352, steps, .29, 13)
    s += t(147, 292, "2897", 16, labels or steps[-1], "M", 400)
    s += rim_icon("run", 147, 272, steps[-1])
    s += gradient_arc(147, 9, 58, batt, .48, 13)
    s += t(147, 74, "48%", 20, labels or batt[-1], "R", 700)
    s += battery(147, 0, batt[-1])
    s += gradient_arc(147, 100, 143, energy, .62, 13)
    s += t(147, 157, "62", 16, labels or energy[-1], "M", 400)
    s += bolt(147, 90, energy[-1])
    s += gradient_arc(147, 196, 238, pulse, .45, 13)
    s += t(147, 253, "68", 16, labels or pulse[-1], "M", 400, rot=253 - 180)
    s += heart(147, 180, "#FF453A")
    return s


def spectrum(bg=None):
    s = dial(bg, "#FFFFFF17", "#FFFFFF")
    s += arcs((["#0E7A3C", "#30D158", "#7CFFB0"], ["#FF453A", "#FF9F0A", "#40C8E0", "#2A8CFF"],
               ["#1FA84A", "#A8E000", "#FFD60A", "#FF9F0A"], ["#FF9F0A", "#FF5A1F", "#D7263D"]), None)
    for x, y in ((208, 122), (122, 208), (294, 208), (208, 294)):
        s += well(x, y, 43)
    s += icon("cloud", 208, 107, "#FFFFFF", 1.25) + text(208, 137, "6°", 28)
    s += icon("flame", 122, 184, "#FF7A1A", .8) + text(122, 208, "1356", 27) + text(122, 231, "ККАЛ", 14, "#8E8E93")
    s += text(294, 186, "ГРУ", 14, "#FF453A") + text(294, 208, "30", 32) + text(294, 233, "СР", 17, "#D1D1D6")
    s += icon("sunset", 208, 281, "#FF9F6E", 1.15) + text(208, 310, "15:45", 26)
    return s + hands("#FF2D2D")


def ultra(bg=None):
    cream, orange = "#F5F0E6", "#FF6A13"
    s = dial(bg, "#FF6A1326", cream)
    s += arcs((["#8A8478", cream], ["#8A8478", cream], ["#A04410", orange], ["#A04410", orange]), cream)
    days = ["ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "НД"]
    for i, d in enumerate(days):
        a = -54 + i * 18
        if d == "СР":
            x, y = pt(119, a)
            s += f'<rect x="{x - 17:.1f}" y="{y - 11:.1f}" width="34" height="22" rx="11" fill="{orange}"/>'
        s += t(119, a, d, 14, "#000" if d == "СР" else cream, weight=700)
        x, y = pt(96, a)
        s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6.5 if d == "СР" else 4.5}" fill="{cream if i <= 2 else "#4A4A4F"}"/>'
    for x, y in ((124, 222), (292, 222), (208, 292)):
        s += well(x, y, 42, "#FF6A1366")
    s += icon("cloud", 124, 201, orange, 1.1) + text(124, 224, "6°", 28, cream) + text(124, 248, "ХМАРНО", 11, "#8E8E93")
    s += icon("flame", 292, 199, orange, .85) + text(292, 223, "1356", 26, cream) + text(292, 247, "ККАЛ", 11, "#8E8E93")
    s += text(208, 270, "30 ГРУ", 14, orange, weight=700) + text(208, 294, "15:45", 24, cream) + icon("sunset", 208, 317, orange, .8)
    return s + hands(orange, cream)


DEFS = """<defs><radialGradient id="well"><stop offset="0" stop-color="#000" stop-opacity=".95"/><stop offset="1" stop-color="#17171A" stop-opacity=".88"/></radialGradient>
<filter id="shadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-opacity=".75"/></filter>
<filter id="lift"><feComponentTransfer><feFuncR type="linear" slope="3.2"/><feFuncG type="linear" slope="3.2"/><feFuncB type="linear" slope="3.2"/></feComponentTransfer></filter>
<clipPath id="round"><circle cx="208" cy="208" r="208"/></clipPath></defs>"""

FACES = [("M · Спектр", spectrum(), 1), ("N · Ultra Orange", ultra(), 1)]
FACES += [(f"{n} · Спектр + фон «{p.stem[3:]}»", spectrum(p.as_uri()), 1) for n, p in zip("OPQ", BG)]

if __name__ == "__main__":
    html = """<meta charset="utf-8"><style>
@font-face{font-family:T;src:url(Tektur.ttf);font-weight:400 900}@font-face{font-family:M;src:url(Michroma.ttf)}@font-face{font-family:R;src:url(RobotoCondensed.ttf);font-weight:100 900}
body{margin:0;background:#2c2c2e;color:#fff;font:700 28px T;width:1890px;display:flex;flex-wrap:wrap}
figure{margin:0;width:630px;text-align:center;padding:16px 0}svg{display:block;margin:12px auto}</style>"""
    for name, body, _ in FACES:
        html += (f'<figure><figcaption>{name}</figcaption><svg width="600" height="600" viewBox="0 0 416 416">{DEFS}'
                 f'<g clip-path="url(#round)">{body}</g></svg></figure>')
    (HERE / "pro.html").write_text(html)
    height = 670 * math.ceil(len(FACES) / 3)
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                    "--hide-scrollbars", f"--window-size=1890,{height}", f"--screenshot={HERE / 'pro.png'}",
                    (HERE / "pro.html").as_uri()], check=True, capture_output=True, timeout=90)
    print(len(FACES), "faces, backgrounds:", [p.name for p in BG])

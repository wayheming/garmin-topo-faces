"""Hybrid analog + digital faces over a colour topo map. Run: python3 hybrid.py -> hybrid.png"""
import math, pathlib, subprocess
from gen import C, icon
from pro import DEFS, arc, arcs, dial, gradient_arc, mix, pt, t, text, well

HERE = pathlib.Path(__file__).resolve().parent
ORANGE, CREAM, GREY = "#FF6A13", "#F5F0E6", "#8E8E93"
SPECTRUM = (["#0E7A3C", "#30D158", "#7CFFB0"], ["#FF453A", "#FF9F0A", "#40C8E0", "#2A8CFF"],
            ["#1FA84A", "#A8E000", "#FFD60A", "#FF9F0A"], ["#FF9F0A", "#FF5A1F", "#D7263D"])
AMBER = (["#8A8478", CREAM], ["#8A8478", CREAM], ["#A04410", ORANGE], ["#A04410", ORANGE])


def height(x, y):
    peaks = ((92, 118, 1.0, 62), (318, 300, .95, 72), (300, 92, .6, 48), (112, 322, .55, 55), (214, 208, -.45, 70))
    h = sum(a * math.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * s * s)) for px, py, a, s in peaks)
    return h + .07 * math.sin(x / 31 + y / 47) + .05 * math.cos(x / 23 - y / 29)


def topo(colors, step=4, radius=160, field=None, levels=22):
    """Contour lines (marching squares), coloured by elevation."""
    n = 416 // step + 1
    grid = [[(field or height)(i * step, j * step) for i in range(n)] for j in range(n)]
    low, high = min(map(min, grid)), max(map(max, grid))
    out = ""
    for k in range(1, levels):
        level, d = low + (high - low) * k / levels, ""
        for j in range(n - 1):
            for i in range(n - 1):
                corners = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                cross = []
                for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
                    a, b = grid[ay][ax] - level, grid[by][bx] - level
                    if (a > 0) != (b > 0):
                        f = a / (a - b)
                        cross.append(((ax + (bx - ax) * f) * step, (ay + (by - ay) * f) * step))
                for p, q in zip(cross[::2], cross[1::2]):
                    d += f"M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}"
        major = k % 4 == 0
        out += (f'<path d="{d}" fill="none" stroke="{mix(colors, k / levels)}" stroke-width="{1.8 if major else 1}" '
                f'stroke-linecap="round" opacity="{1 if major else .65}"/>')
    return (f'<clipPath id="map"><circle cx="208" cy="208" r="{radius}"/></clipPath><g clip-path="url(#map)">{out}</g>')


MAP_COLOR = ["#2A6BFF", "#19C3B1", "#30D158", "#C8E000", "#FFB000", "#FF5A1F", "#FF2D6F"]
MAP_AMBER = ["#5A3A22", "#8A4A1C", "#C45A14", "#FF6A13", "#FFA04A", "#F5F0E6"]


def base(numeral, map_colors, shade, ticks=True):
    return (dial(None, "#FFFFFF0C", numeral, ticks) + topo(map_colors)
            + f'<radialGradient id="{shade}"><stop offset=".55" stop-color="#000" stop-opacity=".78"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
            + f'<circle cx="208" cy="208" r="158" fill="url(#{shade})"/>')


def rule(x0, y0, x1, y1):
    return f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="#FFFFFF2E" stroke-width="1.5"/>'


def week(accent, ink, now="СР"):
    names = ["ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "НД"]
    s = ""
    for i, d in enumerate(names):
        a, today = -42 + i * 14, d == now
        if today:
            x, y = pt(116, a)
            s += f'<rect x="{x - 16:.1f}" y="{y - 11:.1f}" width="32" height="22" rx="11" fill="{accent}" transform="rotate({a} {x:.1f} {y:.1f})"/>'
        s += t(116, a, d, 14, "#000" if today else (ink if i < names.index(now) else "#6C6C70"), weight=700)
    return s


def floating_hands(accent, second, hour=317.5, minute=210):
    """Hands live outside r=134, so they can never cover the digital time."""
    def blade(a, r0, r1, w, color):
        return (f'<g transform="rotate({a} 208 208)"><path d="M{C - w / 2} {C - r0}L{C - w / 2} {C - r1 + w}L{C} {C - r1}L{C + w / 2} {C - r1 + w}L{C + w / 2} {C - r0}Z" '
                f'fill="{color}" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/>'
                f'<rect x="{C - 1.5}" y="{C - r1 + w + 3}" width="3" height="{r1 - r0 - w - 9}" fill="#000" opacity=".55"/></g>')
    x, y = pt(203, 128)
    return (f'<g filter="url(#shadow)">{blade(hour, 133, 170, 20, "#FFFFFF")}{blade(minute, 133, 200, 15, accent)}</g>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{second}" stroke="#000" stroke-width="2"/>')


def orbit_face(palette, map_colors, accent, ink, shade, labels=None):
    s = base(ink, map_colors, shade) + arcs(palette, labels) + week(accent, ink)
    s += icon("cloud", 138, 147, ink, .95) + text(171, 147, "6°", 28, ink) + rule(206, 136, 206, 159) + text(254, 147, "30 ГРУ", 22, accent, weight=700)
    s += (f'<text x="208" y="201" font-family="T" font-size="76" font-weight="800" text-anchor="middle" dominant-baseline="central" fill="{ink}">'
          f'10<tspan fill="{accent}">:35</tspan></text>')
    s += rule(98, 234, 318, 234) + rule(208, 242, 208, 302)
    s += icon("flame", 118, 256, accent, .75) + text(162, 257, "1356", 26, ink) + icon("sunset", 232, 255, "#FFD60A", .8) + text(276, 257, "15:45", 24, ink)
    s += text(160, 289, "1005 <tspan font-size='12' fill='#8E8E93'>гПа</tspan>", 19, ink) + text(256, 289, "2,1 <tspan font-size='12' fill='#8E8E93'>км</tspan>", 19, ink)
    s += text(208, 319, "▲ 112 <tspan font-size='11' fill='#8E8E93'>м</tspan>", 16, ink)
    return s + floating_hands(accent, "#FF2D2D" if accent != ORANGE else CREAM)


def window_face():
    s = base("#FFFFFF", MAP_COLOR, "shade-w") + arcs(SPECTRUM, None)
    for x, y in ((208, 119), (123, 199), (293, 199)):
        s += well(x, y, 41)
    s += icon("cloud", 208, 104, "#FFF", 1.15) + text(208, 134, "6°", 27)
    s += icon("flame", 123, 176, ORANGE, .72) + text(123, 199, "1356", 25) + text(123, 222, "2,1 км", 13, GREY)
    s += text(293, 177, "СР", 15, "#FF453A") + text(293, 199, "30", 31) + text(293, 224, "1005 гПа", 12, GREY)
    def hand(a, length):
        return (f'<g transform="rotate({a} 208 208)"><rect x="205" y="174" width="6" height="34" fill="#FFF"/>'
                f'<rect x="200" y="{C - length}" width="16" height="{length - 28}" rx="8" fill="#FFF" stroke="#000" stroke-width="2"/>'
                f'<rect x="204" y="{C - length + 7}" width="8" height="{(length - 28) * .7}" rx="4" fill="#101012"/></g>')
    s += (f'<g filter="url(#shadow)">{hand(317.5, 112)}{hand(210, 162)}<rect x="206.7" y="26" width="2.6" height="220" fill="#FF2D2D" transform="rotate(128 208 208)"/></g>'
          '<circle cx="208" cy="208" r="9" fill="#FF2D2D"/><circle cx="208" cy="208" r="4" fill="#000"/>')
    # the window is drawn last: hands pass underneath it
    s += '<g filter="url(#shadow)"><rect x="116" y="238" width="184" height="66" rx="20" fill="#050506" stroke="#5A5A60" stroke-width="2"/></g>'
    s += ('<text x="208" y="272" font-family="T" font-size="55" font-weight="800" text-anchor="middle" dominant-baseline="central" fill="#FFF">'
          '10<tspan fill="#FF9F0A">:35</tspan></text>')
    return s + icon("sunset", 180, 323, "#FF9F6E", .72) + text(218, 323, "15:45", 20)


if __name__ == "__main__":
    FACES = [("R · Парящі стрілки · спектр", orbit_face(SPECTRUM, MAP_COLOR, "#FF9F0A", "#FFFFFF", "shade-r")),
             ("S · Парящі стрілки · Ultra Orange", orbit_face(AMBER, MAP_AMBER, ORANGE, CREAM, "shade-s", CREAM)),
             ("T · Цифрове віконце", window_face())]

    html = """<meta charset="utf-8"><style>
    @font-face{font-family:T;src:url(Tektur.ttf);font-weight:400 900}@font-face{font-family:M;src:url(Michroma.ttf)}
    @font-face{font-family:R;src:url(RobotoCondensed.ttf);font-weight:100 900}
    body{margin:0;background:#2c2c2e;color:#fff;font:700 28px T;width:1890px;display:flex}
    figure{margin:0;width:630px;text-align:center;padding:16px 0}svg{display:block;margin:12px auto}</style>"""
    for name, body in FACES:
        html += (f'<figure><figcaption>{name}</figcaption><svg width="600" height="600" viewBox="0 0 416 416">{DEFS}'
                 f'<g clip-path="url(#round)">{body}</g></svg></figure>')
    (HERE / "hybrid.html").write_text(html)
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                    "--hide-scrollbars", "--window-size=1890,680", f"--screenshot={HERE / 'hybrid.png'}",
                    (HERE / "hybrid.html").as_uri()], check=True, capture_output=True, timeout=90)


"""Mockups 416x416 (epix Gen 2). Run: python3 gen.py -> sheet.png"""
import math, subprocess, pathlib

W, C = 416, 208
WHITE, GREY, CARD, DIM = "#FFFFFF", "#8E8E93", "#1C1C1E", "#6E6E73"
RED, ORANGE, YELLOW, GREEN, CYAN, PINK = "#FF453A", "#FF9F0A", "#FFD60A", "#30D158", "#64D2FF", "#FF375F"

def text(x, y, s, size, fill=WHITE, weight=800, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" dominant-baseline="central">{s}</text>'

def arc(r, a0, a1, color, w, cx=C, cy=C):
    """Clockwise screen degrees, 0 = 3 o'clock."""
    p = lambda a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    return f'<path d="M{x0:.1f} {y0:.1f} A{r} {r} 0 {int(a1 - a0 > 180)} 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>'

def gauge(r, a0, a1, frac, color, w, cx=C, cy=C):
    return f'<g opacity="0.25">{arc(r, a0, a1, color, w, cx, cy)}</g>' + arc(r, a0, a0 + (a1 - a0) * frac, color, w, cx, cy)

def icon(kind, x, y, color, s=1.0):
    d = {
        "cloud": '<path d="M-10 8 a8 8 0 0 1 0-16 a11 11 0 0 1 21 2 a7 7 0 0 1-1 14 z"/>',
        "flame": '<path d="M0-13 C3-6 10-3 10 4 A10 10 0 0 1-10 4 C-10-1-7-4-5-6 C-4-2-2-1 0-1 C2-5-1-8 0-13z"/>',
        "run": '<circle cx="4" cy="-10" r="3.6"/><path d="M-9-3 L-2-6 L3-4 L5 1 L11 2 M1-5 L-3 3 L3 7 L1 13 M-3 3 L-7 8 L-12 8" fill="none" stroke="{c}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "sunset": '<path d="M-8 7 a8 8 0 0 1 16 0 z"/><path d="M-13 11 H13 M0-13 V-4 M-4-8 L0-4 L4-8" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
    }[kind].replace("{c}", color)
    return f'<g transform="translate({x} {y}) scale({s})" fill="{color}">{d}</g>'

def time_row(y, size, hc=WHITE, mc=ORANGE, weight=800):
    return f'<text x="{C}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="middle" dominant-baseline="central" fill="{hc}">10<tspan fill="{mc}">:35</tspan></text>'

def modular():
    o = text(196, 66, "СР 30", 32, RED, anchor="end") + icon("cloud", 232, 66, CYAN, 1.15) + text(254, 66, "6°", 32, CYAN, anchor="start")
    o += time_row(164, 128)
    for i, (k, v, c) in enumerate([("sunset", "15:45", YELLOW), ("flame", "1356", PINK), ("run", "2897", GREEN)]):
        x = 42 + i * 113
        o += f'<rect x="{x}" y="236" width="106" height="88" rx="24" fill="{CARD}"/>' + icon(k, x + 53, 262, c) + text(x + 53, 299, v, 31, c)
    # battery: bottom arc, fills left to right (counter-clockwise on screen)
    full = arc(193, 62, 118, GREEN, 11)
    o += f'<g opacity="0.25">{full}</g>' + arc(193, 118 - 56 * 0.48, 118, GREEN, 11) + text(C, 362, "48%", 30)
    return o

def rings():
    o = gauge(198, 135, 405, .48, GREEN, 13) + gauge(181, 135, 405, .29, CYAN, 13) + gauge(164, 135, 405, .60, PINK, 13)
    o += icon("cloud", 184, 94, WHITE) + text(204, 94, "6°", 28, anchor="start")
    o += text(C, 132, "СР 30", 30, RED) + time_row(204, 104)
    o += icon("flame", 102, 272, PINK) + text(118, 272, "1356", 31, PINK, anchor="start")
    o += icon("run", 230, 272, CYAN) + text(248, 272, "2897", 31, CYAN, anchor="start")
    o += icon("sunset", 164, 314, YELLOW) + text(182, 314, "15:45", 28, YELLOW, anchor="start")
    o += text(C, 370, "48%", 30, GREEN)
    return o

def stacked():
    o = text(C, 40, "СР 30", 30, RED)
    o += text(C, 148, "10", 128, WHITE, 900) + text(C, 268, "35", 128, ORANGE, 900)
    for x, y, k, v, c, f in [(74, 126, "cloud", "6°", CYAN, None), (342, 126, "flame", "1356", PINK, .60),
                             (74, 290, "sunset", "15:45", YELLOW, .42), (342, 290, "run", "2897", GREEN, .29)]:
        o += f'<circle cx="{x}" cy="{y}" r="49" fill="{CARD}"/>'
        if f: o += gauge(45, 135, 405, f, c, 7, x, y)
        o += icon(k, x, y - 14, c) + text(x, y + 17, v, 27)
    full = arc(193, 62, 118, GREEN, 11)
    o += f'<g opacity="0.25">{full}</g>' + arc(193, 118 - 56 * .48, 118, GREEN, 11) + text(C, 366, "48%", 30)
    return o

# always-on: thin digits, no fills (<10% lit pixels)
def aod_modular(): return text(C, 100, "СР 30", 28, DIM, 400) + time_row(208, 128, "#AEAEB2", "#B36F07", 200)
def aod_rings():   return text(C, 118, "СР 30", 28, DIM, 400) + time_row(208, 104, "#AEAEB2", "#B36F07", 200) + gauge(198, 135, 405, .48, "#1E8A3A", 3)
def aod_stacked(): return text(C, 148, "10", 134, "#AEAEB2", 200) + text(C, 268, "35", 134, "#B36F07", 200)

def face(body):
    return f'<svg width="416" height="416" viewBox="0 0 416 416"><circle cx="208" cy="208" r="208" fill="#000"/>{body}</svg>'

if __name__ == "__main__":
    rows = [("A · Modular", modular, aod_modular), ("B · Rings", rings, aod_rings), ("C · Stacked", stacked, aod_stacked)]
    html = """<meta charset="utf-8"><style>@font-face{font-family:N;src:url(Nunito.ttf);font-weight:200 1000}
    body{margin:0;background:#2c2c2e;color:#fff;font-family:N;width:1488px}text{font-family:N;font-variant-numeric:tabular-nums}
    .col{display:inline-block;width:496px;text-align:center;padding:20px 0}svg{display:block;margin:16px auto}h2{margin:0;font-size:30px}</style>"""
    for name, on, aod in rows:
        html += f'<div class="col"><h2>{name}</h2>{face(on())}{face(aod())}</div>'
    here = pathlib.Path(__file__).resolve().parent
    (here / "sheet.html").write_text(html)
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--window-size=1488,952", f"--screenshot={here/'sheet.png'}", (here / "sheet.html").as_uri()], check=True, capture_output=True, timeout=60)

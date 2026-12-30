"""Renders the watch face bitmaps, fonts and palettes. Run: python3 tools/assets.py"""
import pathlib, random, re, subprocess, sys, uuid
from PIL import Image, ImageDraw, ImageFont

from drawing import CHROME, arc, battery, bolt, icon, label, sun, topo, week

ROOT = pathlib.Path(__file__).resolve().parents[1]
TTF = ROOT / "tools/fonts"
FONTS = ROOT / "resources/fonts"
# Ukrainian labels show on watches set to Ukrainian, English ones everywhere else.
# week: the arc, Monday first. days: the always-on line, Sunday first.
LABELS = {
    "en": {"week": ["MO", "TU", "WE", "TH", "FR", "SA", "SU"],
           "days": ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"],
           "months": ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]},
    "uk": {"week": ["ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "НД"],
           "days": ["НД", "ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ"],
           "months": ["СІЧ", "ЛЮТ", "БЕР", "КВІ", "ТРА", "ЧЕР", "ЛИП", "СЕР", "ВЕР", "ЖОВ", "ЛИС", "ГРУ"]},
}
TRACKS = ((50, 102), (258, 310))                                 # battery, body battery
# x, y, radius: weather, calories, sunset, steps, time, date (same positions as in FaceView.mc)
CIRCLES = ((118, 160, 40), (298, 160, 40), (118, 258, 40), (298, 258, 40), (208, 320, 64), (208, 136, 38))
W = 416
ROUND = '<defs><clipPath id="round"><circle cx="208" cy="208" r="208"/></clipPath></defs>'
THEMES = {
    "gold": {  # after the fenix 9 Pro splash
        "name": "Ultra Gold", "ivory": "#F3E8C8", "accent": "#D9B46B", "bright": "#F1DFA8",
        "map": ["#5C4720", "#8A6C30", "#B8934A", "#D9B46B", "#F1DFA8"], "base": "#0C0904", "track": "#221C10",
        "rust": "#7A5A1E",
        "second": "#FFF1C2", "slot": "#17120A", "aod_time": "#8A857A", "aod_date": "#6A5524",
    },
    "red": {
        "name": "Ultra Red", "ivory": "#F5E9E6", "accent": "#FF453A", "bright": "#FFD9D3",
        "map": ["#4A1210", "#7A1E19", "#A82B23", "#D93A30", "#FF6A5E"], "base": "#0C0404", "track": "#241010",
        "rust": "#6E1712",
        "second": "#FFF1EE", "slot": "#190808", "aod_time": "#8A7A78", "aod_date": "#6A1E1A",
    },
}
T = THEMES["gold"]                                               # the theme being rendered
_random = random.Random(9)
_LATTICE = [[_random.random() for _ in range(64)] for _ in range(64)]


def noise(x, y):
    """Smooth value noise on a random lattice."""
    i, j = int(x), int(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    a, b = _LATTICE[j % 64][i % 64], _LATTICE[j % 64][(i + 1) % 64]
    c, d = _LATTICE[(j + 1) % 64][i % 64], _LATTICE[(j + 1) % 64][(i + 1) % 64]
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v


def terrain(x, y):
    """Two octaves: organic contour lines, without the fine grain."""
    return noise(x / 105, y / 105) + .3 * noise(x / 52 + 11, y / 52 + 5)


def numerals():
    s = f'<g transform="{ZOOM}" stroke="#000" stroke-width="6" style="paint-order:stroke">'
    return s + "".join(label(178, h * 30, h, 25, T["bright"], "M", 400) for h in range(1, 13)) + "</g>"
K = 1.1                                                          # no own tick ring, so the dial grows
ZOOM = f"translate(208 208) scale({K}) translate(-208 -208)"


def background():
    """The map fills the whole screen. The hands are drawn over it, under everything else."""
    full = f'<circle cx="208" cy="208" r="208" fill="{T["base"]}"/>{topo(T["map"], terrain)}'
    shade = ('<radialGradient id="shade"><stop offset=".55" stop-color="#000" stop-opacity=".78"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
             '<circle cx="208" cy="208" r="174" fill="url(#shade)"/>')
    return f'<g clip-path="url(#round)">{full}{shade}{numerals()}</g>'


def gauge_tracks():
    """Empty side gauges and their icons; they lie over the hands."""
    gauges = "".join(arc(147, a0, a1, T["track"], 12.75) for a0, a1 in TRACKS) + battery(147, 40, T["accent"]) + bolt(147, 320, T["accent"])
    return f'<g transform="{ZOOM}">{gauges}</g>'


def overlay():
    """Static elements above the hands: side gauges and the discs behind the data circles."""
    return gauge_tracks() + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#08080A" fill-opacity=".74"/>' for x, y, r in CIRCLES)


def weather_icons():
    """44x36 cells, centred on (22, 18)."""
    cloud = icon("cloud", 22, 18, T["accent"], .95)
    rays = "".join(f'<path d="M22 5V1" stroke="{T["accent"]}" stroke-width="3" stroke-linecap="round" transform="rotate({a} 22 18)"/>' for a in range(0, 360, 45))
    high = icon("cloud", 22, 13, T["accent"], .8)
    return {
        "w_clear": f'<circle cx="22" cy="18" r="8" fill="{T["accent"]}"/>{rays}',
        "w_partly": f'<circle cx="31" cy="11" r="8" fill="{T["accent"]}"/><g stroke="#08080A" stroke-width="2.5">{icon("cloud", 20, 21, T["accent"], .85)}</g>',
        "w_cloud": cloud,
        "w_rain": high + "".join(f'<path d="M{x} 25l-3 8" stroke="{T["accent"]}" stroke-width="3" stroke-linecap="round"/>' for x in (17, 25, 33)),
        "w_snow": high + "".join(f'<circle cx="{x}" cy="{y}" r="2.5" fill="{T["accent"]}"/>' for x, y in ((14, 27), (22, 32), (30, 27))),
        "w_storm": high + f'<path d="M24 20l-9 9h6l-3 7 10-10h-6z" fill="{T["accent"]}"/>',
    }


def sprites(draw):
    """One Chrome shot: every bitmap is a 416x416 cell in a transparent grid, then cropped."""
    draw.mkdir(parents=True, exist_ok=True)
    cells = [("bg", background(), (0, 0, W, W)), ("overlay", overlay(), (0, 0, W, W))]
    # one weekday strip per day and language; today's label is black on the pill, so it gets no black rim
    for lang, words in LABELS.items():
        for i in range(7):
            strip = week(T["accent"], T["ivory"], words["week"], i).replace('fill="#000"', 'fill="#000" stroke="none"')
            cells.append((f"week_{lang}{i}", f'<g transform="{ZOOM}" stroke="#000" stroke-width="4" style="paint-order:stroke">{strip}</g>', (78, 61, 338, 145)))
    cells += [(k, v, (0, 0, 48, 40)) for k, v in weather_icons().items()]
    cells += [(n, sun(rising, 16, 18, T["accent"]), (0, 0, 36, 36)) for n, rising in (("sunset", False), ("sunrise", True))]
    cells += [(n, icon(n, 20, 20, T["accent"], .8), (0, 0, 40, 40)) for n in ("flame", "run")]
    cols = 4
    rows = -(-len(cells) // cols)
    html = ('<style>@font-face{font-family:T;src:url(Tektur.ttf);font-weight:400 900}@font-face{font-family:M;src:url(Michroma.ttf)}'
            f'body{{margin:0;width:{cols * W}px;display:flex;flex-wrap:wrap}}svg{{display:block}}</style><meta charset="utf-8">')
    html += "".join(f'<svg width="{W}" height="{W}" viewBox="0 0 {W} {W}">{ROUND}{body}</svg>' for _, body, _ in cells)
    page, shot = TTF / "assets.html", TTF / "assets.png"   # next to the fonts it loads
    page.write_text(html)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    f"--window-size={cols * W},{rows * W}", f"--screenshot={shot}", page.as_uri()],
                   check=True, capture_output=True, timeout=120)
    sheet = Image.open(shot).convert("RGBA")
    assert sheet.size == (cols * W, rows * W), sheet.size
    for i, (name, _, (x0, y0, x1, y1)) in enumerate(cells):
        ox, oy = i % cols * W, i // cols * W
        cell = sheet.crop((ox + x0, oy + y0, ox + x1, oy + y1))
        assert cell.getbbox(), f"{name} is empty"
        if not name.startswith(("bg", "overlay", "week")):
            cell = cell.crop(cell.getbbox())
        cell.save(draw / f"{name}.png")
    page.unlink(), shot.unlink()
    face = Image.alpha_composite(Image.open(draw / "bg.png").convert("RGBA"), Image.open(draw / "overlay.png").convert("RGBA"))
    icon_ = face.resize((60, 60), Image.LANCZOS)
    icon_.save(draw / "launcher.png")
    names = [c[0] for c in cells] + ["launcher"]
    xml = "".join(f'    <bitmap id="{n}" filename="{n}.png" packingFormat="png"/>\n' for n in names)
    (draw / "drawables.xml").write_text(f"<drawables>\n{xml}</drawables>\n")


def bmfont(name, size, weight, chars, face="Tektur.ttf"):
    """AngelCode BMFont whose line box is centred on the capitals, so VCENTER centres the digits."""
    font = ImageFont.truetype(str(TTF / face), size)
    if face != "Michroma.ttf":                                   # static font, no axes
        axes = {b"Width": 100, b"Weight": weight}
        font.set_variation_by_axes([axes[a["name"]] for a in font.get_variation_axes()])
    # Tektur's percent sign reads like "/.", so that one glyph comes from Roboto Condensed
    sign = ImageFont.truetype(str(TTF / "RobotoCondensed.ttf"), size)
    sign.set_variation_by_axes([weight])
    pick = lambda ch: sign if ch == "%" else font
    cap = -font.getbbox("H", anchor="ls")[1]
    pad = round(cap * .3)
    glyphs, x, height = [], 1, 1
    for ch in sorted(set(chars)):
        left, top, right, bottom = pick(ch).getbbox(ch, anchor="ls")
        w, h = right - left, bottom - top
        glyphs.append((ch, x, w, h, left, top, round(pick(ch).getlength(ch))))
        x, height = x + w + 2, max(height, h + 2)
    atlas = Image.new("L", (x, height), 0)
    pen = ImageDraw.Draw(atlas)
    for ch, gx, w, h, left, top, _ in glyphs:
        pen.text((gx - left, 1 - top), ch, font=pick(ch), fill=255, anchor="ls")
    atlas.save(FONTS / f"{name}.png")
    lines = [f'info face="{name}" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=1,1',
             f"common lineHeight={cap + 2 * pad} base={cap + pad} scaleW={atlas.width} scaleH={atlas.height} pages=1 packed=0",
             f'page id=0 file="{name}.png"', f"chars count={len(glyphs)}"]
    lines += [f"char id={ord(ch)} x={gx} y=1 width={w} height={h} xoffset={left} yoffset={cap + pad + top} xadvance={adv} page=0 chnl=15"
              for ch, gx, w, h, left, top, adv in glyphs]
    (FONTS / f"{name}.fnt").write_text("\n".join(lines) + "\n")


def labels_file():
    """source/Labels.mc: the same words the bitmaps use."""
    consts = "".join(f"    const {key.upper()}_{lang.upper()} = [{', '.join(chr(34) + w + chr(34) for w in words[key])}];\n"
                     for lang, words in LABELS.items() for key in ("days", "months"))
    (ROOT / "source/Labels.mc").write_text(f"// Generated by tools/assets.py, edit LABELS there.\nmodule Labels {{\n{consts}}}\n")


def fonts():
    digits = "0123456789"
    words = " " + "".join(w for lang in LABELS.values() for key in ("days", "months") for w in lang[key])
    spec = {"time": (52, 800, digits + ":"), "ring": (24, 700, digits + ":-°%"),
            "arc": (22, 700, digits + "-%"),
            "date": (24, 700, digits + words),
            "aod": (95, 400, digits + ":"),
            "aod_small": (29, 700, digits + words + "-°")}
    for name, args in spec.items():
        bmfont(name, *args)
    xml = "".join(f'    <font id="{n}" filename="{n}.fnt" antialias="true"/>\n' for n in spec)
    (FONTS / "fonts.xml").write_text(f"<fonts>\n{xml}</fonts>\n")


def project_files(key):
    """Jungle and manifest of a new theme. Existing ones are kept: the app id identifies the face on a watch."""
    if key == "gold":
        return
    manifest, jungle = ROOT / f"manifest-{key}.xml", ROOT / f"{key}.jungle"
    if not manifest.exists():
        base = (ROOT / "manifest.xml").read_text()
        manifest.write_text(re.sub(r'id="[0-9a-f]{32}"', f'id="{uuid.uuid4().hex}"', base))
    jungle.write_text(f"project.manifest = {manifest.name}\nbase.sourcePath = source;themes/{key}/source\n"
                      f"base.resourcePath = resources;themes/{key}/resources\n")


def theme_files(key):
    """Writes themes/<key>: drawables, app name and the colors the Monkey C code uses."""
    global T
    T = THEMES[key]
    root = ROOT / "themes" / key
    project_files(key)
    sprites(root / "resources/drawables")
    (root / "resources/strings").mkdir(parents=True, exist_ok=True)
    (root / "resources/strings/strings.xml").write_text(f'<strings>\n    <string id="AppName">{T["name"]}</string>\n</strings>\n')
    colors = ("accent", "ivory", "rust", "second", "slot", "aod_time", "aod_date")
    consts = "".join(f"    const {c.upper().replace('IVORY', 'CREAM')} = 0x{T[c][1:]};\n" for c in colors)
    (root / "source").mkdir(exist_ok=True)
    (root / "source/Theme.mc").write_text(f"// Generated by tools/assets.py, edit the palette there.\nmodule Theme {{\n{consts}}}\n")


if __name__ == "__main__":
    for theme in sys.argv[1:] or THEMES:
        theme_files(theme)
    fonts()
    labels_file()
    print("themes:", ", ".join(sys.argv[1:] or THEMES))

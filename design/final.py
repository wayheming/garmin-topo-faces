"""Chosen face: Ultra Orange, floating hands, topo map. Run: python3 final.py -> final.png
Fails if anything in the centre leaves its circle."""
import os, pathlib, re, shutil, subprocess
from gen import icon
from hybrid import AMBER, CREAM, MAP_AMBER, ORANGE, base, floating_hands, rule, week
from pro import DEFS, arcs, pt, text

HERE = pathlib.Path(__file__).resolve().parent
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") \
    or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
RISE, SET = 7 * 60 + 48, 15 * 60 + 45  # sample values; the watch supplies the real ones
hm = lambda m: f"{m // 60:02d}:{m % 60:02d}"


def sun(m, x, y):
    """Next sun event: sunset during the day, sunrise after it."""
    up = not RISE <= m < SET
    arrow = "M0 -3V-13M-4 -9L0 -13L4 -9" if up else "M0 -13V-4M-4 -8L0 -4L4 -8"
    return (f'<g transform="translate({x} {y}) scale(.8)" fill="#FFD60A"><path d="M-8 7a8 8 0 0 1 16 0z"/>'
            f'<path d="M-13 11H13{arrow}" fill="none" stroke="#FFD60A" stroke-width="3" stroke-linecap="round"/></g>',
            hm(RISE if up else SET))


def face(m):
    ink, accent = CREAM, ORANGE
    s = base(ink, MAP_AMBER, f"shade{m}") + arcs(AMBER, ink) + '<g data-r="132">' + week(accent, ink)
    s += icon("cloud", 140, 147, ink, .95) + text(173, 147, "6°", 28, ink) + rule(206, 136, 206, 159) + text(253, 147, "30 ГРУ", 22, accent, weight=700)
    s += (f'<text x="208" y="201" font-family="T" font-size="72" font-weight="800" text-anchor="middle" dominant-baseline="central" fill="{ink}">'
          f'{m // 60:02d}<tspan fill="{accent}">:{m % 60:02d}</tspan></text>')
    s += rule(100, 236, 316, 236) + rule(208, 248, 208, 292)
    sun_icon, sun_time = sun(m, 225, 269)
    s += icon("flame", 119, 270, accent, .85) + text(164, 271, "1356", 29, ink) + sun_icon + text(273, 271, sun_time, 27, ink)
    return s + "</g>" + floating_hands(ORANGE, CREAM, m % 720 / 2, m % 60 * 6)


CHECK = """<pre id="fit"></pre><script>
document.fonts.ready.then(() => {
  const bad = [];
  for (const g of document.querySelectorAll('[data-r]')) {
    const svg = g.ownerSVGElement, back = svg.getScreenCTM().inverse();
    for (const el of g.querySelectorAll('text, g[transform], rect')) {
      const b = el.getBBox(), m = back.multiply(el.getScreenCTM());
      const far = Math.max(...[[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]]
        .map(([x, y]) => { const p = new DOMPoint(x, y).matrixTransform(m); return Math.hypot(p.x - 208, p.y - 208); }));
      if (far > +g.dataset.r) bad.push((el.textContent || el.tagName) + ' r=' + far.toFixed(0));
    }
  }
  document.getElementById('fit').textContent = 'FIT:' + (bad.join('; ') || 'ok') + ':END';
});
</script>"""

if __name__ == "__main__":
    html = """<meta charset="utf-8"><style>
@font-face{font-family:T;src:url(Tektur.ttf);font-weight:400 900}@font-face{font-family:M;src:url(Michroma.ttf)}
@font-face{font-family:R;src:url(RobotoCondensed.ttf);font-weight:100 900}
body{margin:0;background:#2c2c2e;color:#fff;font:700 28px T;width:1260px;display:flex;flex-wrap:wrap}
figure{margin:0;width:630px;text-align:center;padding:16px 0}svg{display:block;margin:12px auto}#fit{display:none}</style>"""
    for name, m in (("Вдень: захід сонця", 10 * 60 + 35), ("Увечері: схід сонця", 18 * 60 + 20)):
        html += (f'<figure><figcaption>{name}</figcaption><svg width="600" height="600" viewBox="0 0 416 416">{DEFS}'
                 f'<g clip-path="url(#round)">{face(m)}</g></svg></figure>')
    (HERE / "final.html").write_text(html + CHECK)
    run = lambda *a: subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=3000",
                                     "--window-size=1260,680", *a, (HERE / "final.html").as_uri()], check=True, capture_output=True, text=True, timeout=90).stdout
    run(f"--screenshot={HERE / 'final.png'}")
    print(re.search(r"FIT:(.*?):END</pre>", run("--dump-dom"), re.S).group(1))

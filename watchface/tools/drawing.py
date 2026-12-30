"""SVG building blocks for the watch face bitmaps. Angles are clock degrees: 0 = 12 o'clock, clockwise."""
import math, os, shutil

C = 208                                                           # centre of the 416x416 screen
CHROME = os.environ.get("CHROME") or shutil.which("google-chrome") or shutil.which("chromium") \
    or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

ICONS = {
    "cloud": '<path d="M-10 8 a8 8 0 0 1 0-16 a11 11 0 0 1 21 2 a7 7 0 0 1-1 14 z"/>',
    "flame": '<path d="M0-13 C3-6 10-3 10 4 A10 10 0 0 1-10 4 C-10-1-7-4-5-6 C-4-2-2-1 0-1 C2-5-1-8 0-13z"/>',
    "run": '<circle cx="4" cy="-10" r="3.6"/><path d="M-9-3 L-2-6 L3-4 L5 1 L11 2 M1-5 L-3 3 L3 7 L1 13 M-3 3 L-7 8 L-12 8" fill="none" stroke="{c}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
}


def icon(kind, x, y, color, s=1.0):
    return f'<g transform="translate({x} {y}) scale({s})" fill="{color}">{ICONS[kind].replace("{c}", color)}</g>'


def sun(rising, x, y, color):
    """Half sun over the horizon with an arrow: up for sunrise, down for sunset."""
    arrow = "M0 -3V-13M-4 -9L0 -13L4 -9" if rising else "M0 -13V-4M-4 -8L0 -4L4 -8"
    return (f'<g transform="translate({x} {y}) scale(.8)" fill="{color}"><path d="M-8 7a8 8 0 0 1 16 0z"/>'
            f'<path d="M-13 11H13{arrow}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round"/></g>')


def pt(r, a):
    return C + r * math.sin(math.radians(a)), C - r * math.cos(math.radians(a))


def label(r, a, value, size, fill, font="T", weight=600):
    """Text on a circle, tangential; flipped in the lower half so it stays readable."""
    x, y = pt(r, a)
    rot = a - 180 if 90 < a % 360 < 270 else a
    turn = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="middle" dominant-baseline="central"{turn}>{value}</text>')


def arc(r, a0, a1, color, width):
    """Arc with square ends."""
    (x0, y0), (x1, y1) = pt(r, a0), pt(r, a1)
    return (f'<path d="M{x0:.2f} {y0:.2f}A{r} {r} 0 {int(abs(a1 - a0) > 180)} 1 {x1:.2f} {y1:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="butt" />')


def battery(r, a, color):
    x, y = pt(r, a)
    return f'<g transform="translate({x:.1f} {y:.1f})"><rect x="-4" y="-8" width="8" height="17" rx="2" fill="{color}"/><rect x="-2" y="-11" width="4" height="3" fill="{color}"/></g>'


def bolt(r, a, color):
    x, y = pt(r, a)
    return f'<path transform="translate({x:.1f} {y:.1f})" d="M2-10L-7 2H-1L-3 10L7-3H1z" fill="{color}"/>'


def mix(stops, q):
    """Colour at position q (0..1) of a gradient given as hex stops."""
    i = min(int(q * (len(stops) - 1)), len(stops) - 2)
    f = q * (len(stops) - 1) - i
    a, b = (bytes.fromhex(c[1:]) for c in stops[i:i + 2])
    return "#" + "".join(f"{round(x + (y - x) * f):02X}" for x, y in zip(a, b))


def topo(colors, field, step=3, radius=208, levels=12):
    """Contour lines of field(x, y) (marching squares), coloured by elevation."""
    n = 416 // step + 1
    grid = [[field(i * step, j * step) for i in range(n)] for j in range(n)]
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


def week(accent, ink, names, today):
    """Weekday arc, Monday first: past days in ink, today on a pill, the rest dimmed."""
    s = ""
    for i, name in enumerate(names):
        a = -42 + i * 14
        if i == today:
            x, y = pt(116, a)
            s += f'<rect x="{x - 16:.1f}" y="{y - 11:.1f}" width="32" height="22" rx="11" fill="{accent}" transform="rotate({a} {x:.1f} {y:.1f})"/>'
        s += label(116, a, name, 14, "#000" if i == today else (ink if i < today else "#6C6C70"), weight=700)
    return s

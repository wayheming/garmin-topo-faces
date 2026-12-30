import Toybox.Graphics;
import Toybox.Math;

// Full hands from the centre, reaching over the numerals: straight blades in the theme color with a dark slot.
module Hands {
    const ACCENT = Theme.ACCENT;
    const SECOND = Theme.SECOND;
    const SLOT = Theme.SLOT;

    function hand(dc, angle, length, width) {
        // black rim first, so the hand stands out over the map
        blade(dc, angle, -24, length + 3, width + 4, Graphics.COLOR_BLACK);
        blade(dc, angle, -22, length, width, ACCENT);
        bar(dc, angle, 34, length - width - 8, width / 3, SLOT);
    }

    function second(dc, angle) {
        bar(dc, angle, -42, 202, 2, SECOND);
    }

    // Parallel sides, pointed tip.
    function blade(dc, angle, from, to, width, color) {
        var half = width / 2.0;
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon([point(angle, -half, from), point(angle, -half, to - width), point(angle, 0, to),
                        point(angle, half, to - width), point(angle, half, from)]);
    }

    function hub(dc) {
        dc.setColor(ACCENT, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(208, 208, 11);
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(208, 208, 4);
    }

    function bar(dc, angle, from, to, width, color) {
        var half = width / 2.0;
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon([point(angle, -half, from), point(angle, -half, to),
                        point(angle, half, to), point(angle, half, from)]);
    }

    // x is the offset across the hand, r the distance along it.
    function point(angle, x, r) {
        var rad = Math.toRadians(angle);
        var sin = Math.sin(rad);
        var cos = Math.cos(rad);
        return [208 + r * sin + x * cos, 208 - r * cos + x * sin];
    }
}

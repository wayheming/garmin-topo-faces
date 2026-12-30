import Toybox.Graphics;

// Angles here are clock degrees (0 = 12 o'clock, clockwise), as in the mockup.
module Arcs {
    const RADIUS = 162;
    const WIDTH = 12;
    const SEGMENTS = 12;
    const TRACK = 0x1D1D20;

    function mix(a, b, q) {
        var color = 0;
        for (var shift = 16; shift >= 0; shift -= 8) {
            var from = (a >> shift) & 0xFF;
            var to = (b >> shift) & 0xFF;
            color |= (from + (to - from) * q).toNumber() << shift;
        }
        return color;
    }

    // Gradient arc built from solid segments; the part beyond frac is dimmed.
    function draw(dc, start, end, from, to, frac, reverse) {
        dc.setPenWidth(WIDTH);
        for (var i = 0; i < SEGMENTS; i++) {
            var a0 = start + (end - start) * i / SEGMENTS;
            var a1 = start + (end - start) * (i + 1) / SEGMENTS;
            var q = (i + 0.5) / SEGMENTS;
            dc.setColor(shade(from, to, reverse ? 1 - q : q, frac), Graphics.COLOR_TRANSPARENT);
            dc.drawArc(208, 208, RADIUS, Graphics.ARC_CLOCKWISE, (450 - a0) % 360, (450 - a1) % 360);
        }
    }

    function shade(from, to, q, frac) {
        var color = mix(from, to, q);
        return q <= frac ? color : mix(TRACK, color, 0.3);
    }
}

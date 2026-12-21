"""⋔ path dependence / hysteresis: a pitchfork. One stem, an arch over it:
where you can go next depends on which tine you are already on."""

from glyphs import params as P
from glyphs.draw import arc, glyph, polyline, rect, stroke, union

R = 250              # arch radius at the stroke centre


def draw():
    cy = P.AXIS
    top, bottom = cy + P.CIRCLE / 2, cy - P.CIRCLE / 2
    arch_cy = top - R - P.STROKE / 2
    half = P.STROKE / 2
    arch = stroke(arc(0, arch_cy, R, 0, 180), P.STROKE)
    legs = stroke(polyline([(-R, arch_cy), (-R, bottom)]), P.STROKE), stroke(polyline([(R, arch_cy), (R, bottom)]), P.STROKE)
    return glyph(union(arch, *legs, rect(-half, bottom, half, top)))

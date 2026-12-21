"""⊗ fragile: a thin ring cracked open at four points, with an X running
through the cracks. Light weight and broken outline read as "breaks under stress"."""

import math

from glyphs import params as P
from glyphs.draw import arc, glyph, polyline, stroke, union

WEIGHT = 60          # deliberately lighter than STROKE
CRACK = 26           # half-width of each gap in the ring, in degrees
R = (P.CIRCLE - WEIGHT) / 2


def draw():
    cy = P.AXIS
    parts = [
        stroke(arc(0, cy, R, a + CRACK, a + 90 - CRACK), WEIGHT)
        for a in (45, 135, 225, 315)
    ]
    reach = R + WEIGHT / 2
    for a in (45, 135):
        dx, dy = reach * math.cos(math.radians(a)), reach * math.sin(math.radians(a))
        parts.append(stroke(polyline([(-dx, cy - dy), (dx, cy + dy)]), P.STROKE))
    return glyph(union(*parts))

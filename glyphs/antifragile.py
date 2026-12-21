"""⊛ antifragile: a ring with the six rays of an asterisk bursting through it.
Gains from disorder: the inner mark grows past its container."""

import math

from glyphs import params as P
from glyphs.draw import glyph, polyline, ring, stroke, union

OUTSIDE = 110        # how far the rays extend beyond the ring
INNER = 0            # rays meet in the centre


def draw():
    cy = P.AXIS
    r = P.CIRCLE / 2 + OUTSIDE
    parts = [ring(0, cy, P.CIRCLE, P.STROKE)]
    for i in range(6):
        a = math.radians(90 + 60 * i)
        c, s = math.cos(a), math.sin(a)
        parts.append(stroke(polyline([(INNER * c, cy + INNER * s), (r * c, cy + r * s)]), P.STROKE * 0.85))
    return glyph(union(*parts))

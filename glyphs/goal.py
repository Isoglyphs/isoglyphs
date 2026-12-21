"""◎ goal: a target. A light outer ring around a large solid centre, so the
bullseye stays visible at text size and the ring differs from ⊕'s."""

from glyphs import params as P
from glyphs.draw import dot, glyph, ring, union

RING = 60            # lighter than STROKE
CENTRE = 290


def draw():
    cy = P.AXIS
    return glyph(union(ring(0, cy, P.CIRCLE, RING), dot(0, cy, CENTRE)))

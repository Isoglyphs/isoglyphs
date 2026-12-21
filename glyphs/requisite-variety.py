"""⊜ requisite variety: a ring holding two equal bars that span it wall to
wall. Matching variety with variety: the inside must equal what it faces."""

from glyphs import params as P
from glyphs.draw import glyph, rect, ring, union

BAR_GAP = 200        # centre-to-centre distance of the two bars
BAR = P.STROKE * 0.85


def draw():
    cy = P.AXIS
    r_inner = P.CIRCLE / 2 - P.STROKE
    bars = []
    for y in (cy - BAR_GAP / 2, cy + BAR_GAP / 2):
        # Bars reach into the ring wall so they join it at any height.
        reach = (r_inner ** 2 - (y - cy) ** 2) ** 0.5 + P.STROKE / 2
        bars.append(rect(-reach, y - BAR / 2, reach, y + BAR / 2))
    return glyph(union(ring(0, cy, P.CIRCLE, P.STROKE), *bars))

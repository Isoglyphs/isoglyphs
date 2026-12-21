"""⇢ delay: an arrow whose shaft is broken into dashes. The influence still
arrives, but with gaps in between: time passes along the way. It points the
same way as ⇀ causal, because a delay qualifies a causal link."""

from glyphs import params as P
from glyphs.draw import arrowhead, glyph, polyline, stroke, union

DASH = [140, 95]


def draw():
    cy = P.AXIS
    h = P.ARROW_LENGTH / 2
    head_back = h - P.HEAD_LENGTH + P.HEAD_SWEEP
    # Dash from the tail so the tail end is always a full dash.
    shaft = stroke(polyline([(-h, cy), (head_back + 30, cy)]), P.STROKE, dash=DASH)
    return glyph(union(shaft, arrowhead((h, cy), 0)))

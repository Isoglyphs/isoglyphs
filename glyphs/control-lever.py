"""⫯ control lever: a stick with a round knob on top, standing on a short
base. Tall and narrow, so it never reads as another circled sign."""

from glyphs import params as P
from glyphs.draw import glyph, rect, ring, union

KNOB = 270           # outer diameter of the knob
BASE = 300           # width of the base bar


def draw():
    cy = P.AXIS
    top = cy + P.CIRCLE / 2
    bottom = cy - P.CIRCLE / 2
    half = P.STROKE / 2
    knob_cy = top - KNOB / 2
    return glyph(union(
        ring(0, knob_cy, KNOB, P.STROKE),
        rect(-half, bottom, half, knob_cy - KNOB / 2 + P.STROKE / 2),
        rect(-BASE / 2, bottom, BASE / 2, bottom + P.STROKE),
    ))

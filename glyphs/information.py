"""ⓘ information: a solid disc with the "i" cut out, the familiar
information sign. The only solid circle in the family."""

from glyphs import params as P
from glyphs.draw import circle, difference, dot, glyph, rect

STEM_HEIGHT = 250
TITTLE = 120


def draw():
    cy = P.AXIS
    w = P.STROKE * 1.1
    stem_bottom = cy - 175
    return glyph(difference(
        circle(0, cy, P.CIRCLE * P.SOLID_SCALE / 2),
        rect(-w / 2, stem_bottom, w / 2, stem_bottom + STEM_HEIGHT),
        dot(0, stem_bottom + STEM_HEIGHT + 55 + TITTLE / 2, TITTLE),
    ))

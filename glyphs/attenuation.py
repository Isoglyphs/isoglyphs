"""⇊ attenuation: two downward arrows that converge. Variety is narrowed on
the way down, so the heads (the weight of the glyph) sit together at the bottom."""

from glyphs import params as P
from glyphs.draw import arrow, glyph, union

TOP_SPREAD = 270     # x of each tail from the centre
BOTTOM_SPREAD = 125  # x of each tip from the centre
HEAD = dict(length=220, half_width=110)


def draw():
    cy = P.AXIS
    top, bottom = cy + P.CIRCLE / 2, cy - P.CIRCLE / 2
    return glyph(union(*(
        arrow((s * TOP_SPREAD, top), (s * BOTTOM_SPREAD, bottom), **HEAD) for s in (-1, 1)
    )))

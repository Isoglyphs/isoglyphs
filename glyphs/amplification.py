"""⇈ amplification: two upward arrows that diverge. The mirror of
attenuation: a narrow base opens out, with the heads spread wide at the top."""

from glyphs import params as P
from glyphs.draw import arrow, glyph, union

BOTTOM_SPREAD = 125
TOP_SPREAD = 270
HEAD = dict(length=220, half_width=110)


def draw():
    cy = P.AXIS
    top, bottom = cy + P.CIRCLE / 2, cy - P.CIRCLE / 2
    return glyph(union(*(
        arrow((s * BOTTOM_SPREAD, bottom), (s * TOP_SPREAD, top), **HEAD) for s in (-1, 1)
    )))

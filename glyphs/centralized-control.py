"""⊤ centralised control: a heavy top bar on a single stem.
Authority concentrated at the top, passed down one line."""

from glyphs import params as P
from glyphs.draw import glyph, rect, union

WIDTH = 600


def draw():
    cy = P.AXIS
    top, bottom = cy + P.CIRCLE / 2, cy - P.CIRCLE / 2
    half = P.STROKE / 2
    return glyph(union(
        rect(-WIDTH / 2, top - P.HEAVY, WIDTH / 2, top),
        rect(-half, bottom, half, top),
    ))

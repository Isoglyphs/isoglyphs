"""⧈ subsystem: a square nested in the corner of a larger square. A part
that is itself a whole, after Beer's recursion: viable systems contain
viable systems. Sitting in a corner keeps it from closing into a dot."""

from glyphs import params as P
from glyphs.draw import glyph, square_outline, union

INNER = 370          # outer side of the inner square
INSET = 70           # gap from the outer square's inner edge


def draw():
    cy = P.AXIS
    h = P.SQUARE / 2
    corner = -h + P.STROKE + INSET  # lower-left corner of the inner square
    c = corner + INNER / 2
    return glyph(union(
        square_outline(0, cy, P.SQUARE, P.STROKE),
        square_outline(c, cy + c, INNER, P.STROKE * 0.85),
    ))

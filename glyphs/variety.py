"""⧉ variety: two overlapping squares, offset on the diagonal. More than one
state at once; the stepped outline sets it apart from the nested subsystem."""

from glyphs import params as P
from glyphs.draw import glyph, square_outline, union

SIDE = 420
OFFSET = P.SQUARE - SIDE  # overall extent matches the other squares


def draw():
    cy = P.AXIS
    d = OFFSET / 2
    return glyph(union(
        square_outline(-d, cy + d, SIDE, P.STROKE),
        square_outline(d, cy - d, SIDE, P.STROKE),
    ))

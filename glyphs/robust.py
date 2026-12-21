"""⊡ robust: a square with heavier walls around a solid core. A frame that
holds under stress and a centre that does not move; the core keeps the
squared-dot reading."""

from glyphs import params as P
from glyphs.draw import glyph, square, square_outline, union

WALL = 118           # between STROKE and HEAVY: sturdier than the white box
CORE = 160           # side of the solid square core


def draw():
    cy = P.AXIS
    return glyph(union(square_outline(0, cy, P.SQUARE, WALL), square(0, cy, CORE)))

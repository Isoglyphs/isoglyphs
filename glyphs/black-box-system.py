"""■ black box system: a solid square, the dark twin of the white box.
Nothing inside can be seen."""

from glyphs import params as P
from glyphs.draw import glyph, square


def draw():
    return glyph(square(0, P.AXIS, P.SQUARE * P.SOLID_SCALE))

"""□ white box system: an open square, drawn lighter than the rest of the
squared family: nothing hides the inside. The light twin of the solid black box."""

from glyphs import params as P
from glyphs.draw import glyph, square_outline

WEIGHT = 64          # lighter than STROKE


def draw():
    return glyph(square_outline(0, P.AXIS, P.SQUARE, WEIGHT))

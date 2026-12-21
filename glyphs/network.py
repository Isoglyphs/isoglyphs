"""∷ decentralisation: four equal dots, none at the centre.
Many nodes, no single place where control sits."""

from glyphs import params as P
from glyphs.draw import dot, glyph, union

SPACING = 380        # centre-to-centre
DIAMETER = 175


def draw():
    cy = P.AXIS
    d = SPACING / 2
    return glyph(union(*(dot(sx * d, cy + sy * d, DIAMETER) for sx in (-1, 1) for sy in (-1, 1))))

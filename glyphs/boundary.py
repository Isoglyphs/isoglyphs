"""⬚ boundary: only the four corners of a square, like crop marks. The
boundary is a distinction someone draws, not a wall that is there."""

from glyphs import params as P
from glyphs.draw import glyph, polyline, stroke, union

ARM = 190            # length of each corner arm, measured on the outer edge


def draw():
    cy = P.AXIS
    h = P.SQUARE / 2 - P.STROKE / 2  # centreline of the would-be outline
    arm = ARM - P.STROKE / 2
    corners = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * h, cy + sy * h
            corners.append(stroke(polyline([(x, y - sy * arm), (x, y), (x - sx * arm, y)]), P.STROKE))
    return glyph(union(*corners))

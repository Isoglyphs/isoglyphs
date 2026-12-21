"""⊓ constraint: a square cap. A heavy ceiling on short walls, open below:
the limit sits above, and the walls only hint at the box it closes off."""

from glyphs import params as P
from glyphs.draw import glyph, rect, union

WALL_HEIGHT = 0.72   # share of the square's height the walls come down


def draw():
    cy = P.AXIS
    h = P.SQUARE / 2
    return glyph(union(
        rect(-h, cy + h - P.HEAVY, h, cy + h),
        rect(-h, cy + h - P.SQUARE * WALL_HEIGHT, -h + P.STROKE, cy + h),
        rect(h - P.STROKE, cy + h - P.SQUARE * WALL_HEIGHT, h, cy + h),
    ))

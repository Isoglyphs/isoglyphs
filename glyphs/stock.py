"""⬓ stock / flow: an open tank half full, after the bathtub of Forrester and
Meadows. The level is the stock; its rise and fall is the flow. The open top
keeps it apart from the closed black box."""

from glyphs import params as P
from glyphs.draw import glyph, rect, union

LEVEL = 0.42         # share of the interior height that is filled (just under half reads as "half")


def draw():
    cy = P.AXIS
    h = P.SQUARE / 2
    w = P.STROKE
    inner_h = P.SQUARE - w
    return glyph(union(
        rect(-h, cy - h, -h + w, cy + h),          # left wall
        rect(h - w, cy - h, h, cy + h),            # right wall
        rect(-h, cy - h, h, cy - h + w + inner_h * LEVEL),  # floor and contents
    ))

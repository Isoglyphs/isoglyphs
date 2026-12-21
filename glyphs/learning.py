"""↝ learning / adaptation: an arrow with a wavy shaft. Moving forward by
adjusting course, not in a straight line."""

from glyphs import params as P
from glyphs.draw import arrowhead, glyph, smooth, stroke, union, wave

AMPLITUDE = 80
HEAD = 330            # longer than the standard head, so it starts earlier on the shaft
HEAD_HALF_WIDTH = 200  # clear of the wave's swing (amplitude + half the stroke)
PERIODS = 1.5


def draw():
    cy = P.AXIS
    h = P.ARROW_LENGTH / 2
    shaft_end = h - HEAD * 0.6
    shaft = stroke(smooth(wave(-h, shaft_end, cy, AMPLITUDE, PERIODS)), P.STROKE, join="round")
    return glyph(union(shaft, arrowhead((h, cy), 0, length=HEAD, half_width=HEAD_HALF_WIDTH, sweep=70)))

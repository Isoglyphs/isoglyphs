"""◡ resilience: a ball resting in a cup. Push it and it rolls back: the
classic picture of a system returning to its basin after a disturbance."""

from glyphs import params as P
from glyphs.draw import arc, dot, glyph, stroke, union

R = 300              # cup radius at the stroke centre
BALL = 190


def draw():
    cy = P.AXIS
    bottom = cy - P.CIRCLE / 2
    cup_cy = bottom + P.STROKE / 2 + R
    ball_cy = bottom + P.STROKE + BALL / 2 + 20
    return glyph(union(stroke(arc(0, cup_cy, R, 180, 360), P.STROKE), dot(0, ball_cy, BALL)))

"""∡ signal / measurement: an angle with its measuring arc. A reading taken
against a reference line."""

import math

from glyphs import params as P
from glyphs.draw import arc, glyph, polyline, stroke, union

LENGTH = 620
ANGLE = 42           # degrees between the two rays
ARC_R = 330


def draw():
    cy = P.AXIS
    x0, y0 = -LENGTH / 2, cy - P.CIRCLE / 2 + P.STROKE / 2
    a = math.radians(ANGLE)
    rays = polyline([(x0 + LENGTH, y0), (x0, y0), (x0 + LENGTH * math.cos(a), y0 + LENGTH * math.sin(a))])
    return glyph(union(
        stroke(rays, P.STROKE, join="miter"),
        stroke(arc(x0, y0, ARC_R, -8, ANGLE + 8), P.STROKE * 0.75),
    ))

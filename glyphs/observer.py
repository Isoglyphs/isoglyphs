"""⊙ observer: an eye. Two arcs meet in points around a large solid pupil,
keeping the circle-with-dot reading while giving the glyph its own outline."""

import math

from fontTools.pens.recordingPen import RecordingPen

from glyphs import params as P
from glyphs.draw import arc, dot, glyph, stroke, union

WIDTH = 780          # corner to corner
HEIGHT = 470         # lid to lid
PUPIL = 230


def draw():
    cy = P.AXIS
    half_w, half_h = WIDTH / 2, HEIGHT / 2
    # Circle through (±half_w, 0) and (0, half_h): r and centre offset below.
    r = (half_w ** 2 + half_h ** 2) / (2 * half_h)
    off = r - half_h
    sweep = math.degrees(math.asin(half_w / r))
    upper = arc(0, cy - off, r, 90 - sweep, 90 + sweep)
    lower = arc(0, cy + off, r, 270 - sweep, 270 + sweep)
    # One closed outline, so the lids meet in true mitred points. Stroked as two
    # open arcs, their butt ends left a notch at each corner.
    rec = RecordingPen()
    lower.draw(rec)
    pen = upper.getPen(allow_open_paths=True)
    for op, pts in rec.value:
        if op == "curveTo":
            pen.curveTo(*pts)
    pen.closePath()
    return glyph(union(
        stroke(upper, P.STROKE, join="miter"),
        dot(0, cy, PUPIL),
    ))

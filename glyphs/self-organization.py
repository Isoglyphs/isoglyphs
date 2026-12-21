"""⟡ self-organization: a diamond with concave sides. Four points pulled into
shape from within, with no frame imposed from outside."""

import pathops

from glyphs import params as P
from glyphs.draw import glyph, stroke

HALF_W = 300
HALF_H = 340
PULL = 0.35          # how far each side bows towards the centre (0 = straight)


def draw():
    cy = P.AXIS
    pts = [(0, cy + HALF_H), (HALF_W, cy), (0, cy - HALF_H), (-HALF_W, cy)]
    p = pathops.Path()
    p.moveTo(*pts[0])
    for a, b in zip(pts, pts[1:] + pts[:1]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        p.quadTo(mx * (1 - PULL * 2), cy + (my - cy) * (1 - PULL * 2), *b)
    p.close()
    return glyph(stroke(p, P.STROKE, join="miter"))

"""↷ tipping point: a ball balanced on a crest, with an arrow falling away
down the far side. The unstable twin of ◡ resilience (ball in a basin):
together they are the two halves of Holling's stability landscape. A small
push and the system rolls into a different state.

Redrawn 2026-10-10: the earlier lightning-bolt zigzag read too much like a
Sig rune at text size, so the code point also moved
from ↯ U+21AF to ↷ U+21B7 (see data/deprecated.json)."""

from glyphs import params as P
from glyphs.draw import arc, arrowhead, dot, glyph, polyline, stroke, union

R = 290              # crest radius at the stroke centre
BALL = 170
CLEAR = 25           # gap between ball and crest
START = 165          # left foot of the crest (degrees); asymmetric, the fall side is longer
DROP = 150           # how far the arrow tip falls below the end of the arc


def draw():
    cy = P.AXIS
    ball_cy = cy + P.CIRCLE / 2 - BALL / 2
    hill_cy = ball_cy - BALL / 2 - CLEAR - P.STROKE / 2 - R
    tip = (R, hill_cy - DROP)
    hill = stroke(arc(0, hill_cy, R, 0, START), P.STROKE)
    fall = stroke(polyline([(R, hill_cy + 1), (R, tip[1] + P.HEAD_LENGTH - 70)]), P.STROKE)
    return glyph(union(hill, fall, arrowhead(tip, -90), dot(0, ball_cy, BALL)))

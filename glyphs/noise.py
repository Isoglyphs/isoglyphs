"""∿ noise: a wave with uneven peaks. Variation that does not repeat cleanly
enough to carry a message."""

from glyphs import params as P
from glyphs.draw import glyph, smooth, stroke

WIDTH = 720
# (x fraction, amplitude) for each turning point: deliberately uneven
PEAKS = [(0.0, 0), (0.14, 150), (0.33, -95), (0.5, 120), (0.7, -150), (0.86, 70), (1.0, 0)]


def draw():
    cy = P.AXIS
    pts = [(-WIDTH / 2 + f * WIDTH, cy + amp) for f, amp in PEAKS]
    return glyph(stroke(smooth(pts), P.STROKE, cap="round", join="round"))

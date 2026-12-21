"""⊕ complex system: the root. A ring with a thin, free-standing plus inside it,
kept close to the familiar circled plus as the reference shape of the family.

Redrawn 2026-12-08: the earlier plus was as heavy as the ring and its arms
joined it, which looked like the sun cross ("Celtic cross") used as a
white-supremacist symbol. A hairline plus that stops short of the ring reads
as the mathematical sign instead, and stays apart from ◎ goal at text size."""

from glyphs import params as P
from glyphs.draw import glyph, rect, ring, union

RING = P.STROKE      # same ring weight as before the redraw
ARM = P.HAIRLINE     # a thin plus, so it does not read as a heavy cross
R = P.CIRCLE / 2
GAP = 50             # clear space between the plus and the inner edge of the ring


def draw():
    cy = P.AXIS
    arm = R - RING - GAP  # the arms stop short of the ring
    half = ARM / 2
    return glyph(union(
        ring(0, cy, P.CIRCLE, RING),
        rect(-arm, cy - half, arm, cy + half),
        rect(-half, cy - arm, half, cy + arm),
    ))

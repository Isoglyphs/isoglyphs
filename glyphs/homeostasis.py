"""⇌ homeostasis: two harpoons running in opposite directions, barbs outward.
Two corrections that hold a state between them."""

from glyphs import params as P
from glyphs.draw import arrow, glyph, union


# the same long, shallow barb as ⇀ causal
HEAD = 360
BARB = 190
SWEEP = 130


def draw():
    cy = P.AXIS
    h = P.ARROW_LENGTH / 2 * 0.9
    d = P.PAIR_GAP / 2
    return glyph(union(
        arrow((-h, cy + d), (h, cy + d), side="left", length=HEAD, half_width=BARB, sweep=SWEEP),
        arrow((h, cy - d), (-h, cy - d), side="left", length=HEAD, half_width=BARB, sweep=SWEEP),
    ))

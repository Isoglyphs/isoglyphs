"""⇀ causal: a straight harpoon, one barb above the shaft. The simplest
arrow in the set: a directed influence from one part to another."""

from glyphs import params as P
from glyphs.draw import arrow, glyph


# a long, shallow barb: its back edge starts well down the shaft, so the head
# reads as an arrow head and not a flag at the tip
HEAD = 360
BARB = 190
SWEEP = 130


def draw():
    cy = P.AXIS
    h = P.ARROW_LENGTH / 2
    return glyph(arrow((-h, cy), (h, cy), side="left", length=HEAD, half_width=BARB, sweep=SWEEP))

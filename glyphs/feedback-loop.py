"""↺ feedback loop: an open circle that turns back on itself, anticlockwise,
with a full arrowhead. Output routed back as input."""

import math

from glyphs import params as P
from glyphs.draw import arc, arrowhead, glyph, stroke, union

R = P.CIRCLE / 2 - P.STROKE / 2
START = 80           # degrees: the arc starts just right of the top...
SWEEP = 285          # ...and turns anticlockwise almost all the way round


def draw():
    cy = P.AXIS
    end = START + SWEEP
    a = math.radians(end)
    # Tip continues along the tangent (anticlockwise = angle + 90 degrees).
    tangent = end + 90
    ext = P.HEAD_LENGTH * 0.55
    tip = (R * math.cos(a) + ext * math.cos(math.radians(tangent)),
           cy + R * math.sin(a) + ext * math.sin(math.radians(tangent)))
    return glyph(union(stroke(arc(0, cy, R, START, end), P.STROKE), arrowhead(tip, tangent)))

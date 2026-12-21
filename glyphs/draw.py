"""Drawing primitives shared by the glyph modules.

Every primitive returns a filled `pathops.Path` in font units. Glyph modules
build a shape from these and return `glyph(...)`; overlaps are removed and
contour direction is normalised at build time, so primitives may overlap freely.

Open shapes (lines, arcs, waves) are drawn as centrelines and stroked with
`stroke(...)`, which is how one stroke width can restyle a whole family.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from functools import reduce

import pathops

from . import params as P

KAPPA = 0.5522847498  # cubic Bezier approximation of a quarter circle

CAPS = {"butt": pathops.LineCap.BUTT_CAP, "round": pathops.LineCap.ROUND_CAP, "square": pathops.LineCap.SQUARE_CAP}
JOINS = {"miter": pathops.LineJoin.MITER_JOIN, "round": pathops.LineJoin.ROUND_JOIN, "bevel": pathops.LineJoin.BEVEL_JOIN}


@dataclass
class Glyph:
    path: pathops.Path
    advance: int


# --- Boolean operations -----------------------------------------------------

def union(*paths: pathops.Path) -> pathops.Path:
    return reduce(lambda a, b: pathops.op(a, b, pathops.PathOp.UNION), paths)


def difference(a: pathops.Path, *cut: pathops.Path) -> pathops.Path:
    return pathops.op(a, union(*cut), pathops.PathOp.DIFFERENCE) if cut else a


def intersection(a: pathops.Path, b: pathops.Path) -> pathops.Path:
    return pathops.op(a, b, pathops.PathOp.INTERSECTION)


# --- Filled shapes ----------------------------------------------------------

def polygon(points: list[tuple[float, float]]) -> pathops.Path:
    p = pathops.Path()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    p.close()
    return p


def rect(x0: float, y0: float, x1: float, y1: float) -> pathops.Path:
    return polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def square(cx: float, cy: float, side: float) -> pathops.Path:
    h = side / 2
    return rect(cx - h, cy - h, cx + h, cy + h)


def circle(cx: float, cy: float, r: float) -> pathops.Path:
    k = r * KAPPA
    p = pathops.Path()
    p.moveTo(cx + r, cy)
    p.cubicTo(cx + r, cy + k, cx + k, cy + r, cx, cy + r)
    p.cubicTo(cx - k, cy + r, cx - r, cy + k, cx - r, cy)
    p.cubicTo(cx - r, cy - k, cx - k, cy - r, cx, cy - r)
    p.cubicTo(cx + k, cy - r, cx + r, cy - k, cx + r, cy)
    p.close()
    return p


def ring(cx: float, cy: float, outer_d: float, weight: float) -> pathops.Path:
    """Circle outline whose *outer* edge has diameter outer_d."""
    r = outer_d / 2
    return difference(circle(cx, cy, r), circle(cx, cy, r - weight))


def square_outline(cx: float, cy: float, side: float, weight: float) -> pathops.Path:
    """Square outline whose *outer* edge has the given side."""
    return difference(square(cx, cy, side), square(cx, cy, side - 2 * weight))


def dot(cx: float, cy: float, d: float = P.DOT) -> pathops.Path:
    return circle(cx, cy, d / 2)


# --- Stroked centrelines ----------------------------------------------------

def polyline(points: list[tuple[float, float]], closed: bool = False) -> pathops.Path:
    p = pathops.Path()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    if closed:
        p.close()
    return p


def arc(cx: float, cy: float, r: float, start_deg: float, end_deg: float) -> pathops.Path:
    """Open circular arc, counter-clockwise from start to end (degrees)."""
    p = pathops.Path()
    sweep = end_deg - start_deg
    n = max(1, math.ceil(abs(sweep) / 90))
    step = math.radians(sweep / n)
    a = math.radians(start_deg)
    p.moveTo(cx + r * math.cos(a), cy + r * math.sin(a))
    k = 4 / 3 * math.tan(step / 4) * r
    for _ in range(n):
        b = a + step
        p.cubicTo(
            cx + r * math.cos(a) - k * math.sin(a), cy + r * math.sin(a) + k * math.cos(a),
            cx + r * math.cos(b) + k * math.sin(b), cy + r * math.sin(b) - k * math.cos(b),
            cx + r * math.cos(b), cy + r * math.sin(b),
        )
        a = b
    return p


def smooth(points: list[tuple[float, float]]) -> pathops.Path:
    """Open Catmull-Rom spline through points, as cubic Beziers."""
    pts = [points[0], *points, points[-1]]
    p = pathops.Path()
    p.moveTo(*points[0])
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        p.cubicTo(*c1, *c2, *p2)
    return p


def wave(x0: float, x1: float, cy: float, amplitude: float, periods: float, samples: int = 8) -> list[tuple[float, float]]:
    """Points along a sine wave starting at phase 0 (for `smooth`)."""
    n = max(2, round(periods * samples))
    return [
        (x0 + (x1 - x0) * i / n, cy + amplitude * math.sin(2 * math.pi * periods * i / n))
        for i in range(n + 1)
    ]


def stroke(path: pathops.Path, weight: float = P.STROKE, cap: str = "butt", join: str = "miter",
           dash: list[float] | None = None) -> pathops.Path:
    """Outline a centreline. Conics from the stroker are converted to quadratics."""
    out = pathops.Path()
    out.addPath(path)
    out.stroke(weight, CAPS[cap], JOINS[join], 4, dash_array=dash)
    out.convertConicsToQuads()
    return out


# --- Arrows -----------------------------------------------------------------

def arrowhead(tip: tuple[float, float], angle_deg: float, length: float = P.HEAD_LENGTH,
              half_width: float = P.HEAD_HALF_WIDTH, sweep: float = P.HEAD_SWEEP,
              side: str = "both") -> pathops.Path:
    """Filled head pointing along angle_deg with its point at tip.

    side="left"/"right" draws a harpoon barb on that side of the direction of travel.
    """
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)          # along the shaft
    nx, ny = -uy, ux                           # left of the direction of travel
    tx, ty = tip
    back = (tx - ux * length, ty - uy * length)
    notch = (tx - ux * (length - sweep), ty - uy * (length - sweep))
    left = (back[0] + nx * half_width, back[1] + ny * half_width)
    right = (back[0] - nx * half_width, back[1] - ny * half_width)
    if side == "both":
        return polygon([tip, left, notch, right])
    return polygon([tip, left if side == "left" else right, notch])


def arrow(start: tuple[float, float], end: tuple[float, float], weight: float = P.STROKE,
          side: str = "both", dash: list[float] | None = None, **head) -> pathops.Path:
    """Straight shaft from start to end with a head at end."""
    angle = math.degrees(math.atan2(end[1] - start[1], end[0] - start[0]))
    length = head.get("length", P.HEAD_LENGTH)
    a = math.radians(angle)
    shaft_end = (end[0] - math.cos(a) * length * 0.6, end[1] - math.sin(a) * length * 0.6)
    if side != "both":
        head.setdefault("half_width", P.BARB_HALF_WIDTH)
        shaft_end = end  # a harpoon's shaft runs to the tip, flush with its barb-less edge
    shaft = stroke(polyline([start, shaft_end]), weight, dash=dash)
    return union(shaft, arrowhead(end, angle, side=side, **head))


# --- Placement --------------------------------------------------------------

def glyph(path: pathops.Path, sidebearing: float = P.SIDEBEARING, advance: float | None = None) -> Glyph:
    """Shift the drawing so its ink starts at the left sidebearing.

    With `advance`, the ink is centred in that width instead.
    """
    xmin, _, xmax, _ = path.bounds
    width = xmax - xmin
    if advance is None:
        advance = width + 2 * sidebearing
    dx = (advance - width) / 2 - xmin
    return Glyph(path.transform(translateX=dx), round(advance))

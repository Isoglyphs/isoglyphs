"""△ emergence: a triangle drawn only as its three corners, after Kanizsa's
illusory triangle. No edge is drawn, yet the whole is seen: a property of
the whole that is absent from any of its parts."""

from glyphs import params as P
from glyphs.draw import circle, glyph, intersection, polygon, union

WIDTH = 720
HEIGHT = 620
CORNER = 0.42        # radius of each corner piece, as a share of WIDTH


def draw():
    cy = P.AXIS
    top, bottom = cy + HEIGHT / 2, cy - HEIGHT / 2
    vertices = [(-WIDTH / 2, bottom), (WIDTH / 2, bottom), (0, top)]
    triangle = polygon(vertices)
    r = CORNER * WIDTH
    return glyph(union(*(intersection(triangle, circle(x, y, r)) for x, y in vertices)))

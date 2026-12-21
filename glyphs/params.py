"""Shared design parameters for every Isoglyphs glyph.

All values are in font units (1000 per em). Vertical metrics and stem weight
are measured from STIX Two Text Regular (v2.13), the body face these glyphs
are drawn to sit beside; the math axis comes from STIX Two Math's MATH table.
Change a value here and every glyph that uses it restyles on the next build.
"""

# --- Metrics (from STIX Two Text Regular) -----------------------------------
UPM = 1000
X_HEIGHT = 473
CAP_HEIGHT = 657
ASCENDER = 762          # hhea / OS/2 typo, so line spacing matches the text face
DESCENDER = -238
LINE_GAP = 250
AXIS = 258              # math axis: glyphs are centred vertically on this line

# --- Weight -----------------------------------------------------------------
STROKE = 84             # STIX lowercase stem (l, n) is 83
HEAVY = 160             # a "heavier" wall, e.g. robust
HAIRLINE = 46           # thin strokes; STIX's hairline is ~38-40
DOT = 150               # diameter of a standalone dot

# --- Bodies -----------------------------------------------------------------
# A circle reads smaller than a square of the same width, so the circle is
# drawn slightly larger (optical size compensation).
CIRCLE = 660            # outer diameter of circled glyphs
SQUARE = 600            # outer side of squared glyphs
SOLID_SCALE = 0.9       # solid shapes look bigger than outlines, so draw them smaller
INNER_GAP = 90          # minimum clear space between an outline and its inner mark

# --- Arrows -----------------------------------------------------------------
ARROW_LENGTH = 820      # tip to tail of a horizontal arrow
HEAD_LENGTH = 250       # along the shaft
HEAD_HALF_WIDTH = 150   # perpendicular to the shaft, from the shaft centre
HEAD_SWEEP = 50         # how far the back of the head is swept in (0 = straight)
PAIR_GAP = 260          # centre-to-centre distance of paired arrows/harpoons
BARB_HALF_WIDTH = 200   # a harpoon's single barb is wider, so it reads at text size

# --- Spacing ----------------------------------------------------------------
SIDEBEARING = 70        # each side, so glyphs sit inline like a letter

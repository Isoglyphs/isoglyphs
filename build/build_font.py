"""Build the Isoglyphs font from the glyph modules.

Reads data/dictionary.json for the code points, imports glyphs/<id>.py for
each entry, and writes to dist/:

  Isoglyphs-Regular.otf    CFF outlines
  Isoglyphs-Regular.ttf    TrueType outlines (cubics converted with cu2qu)
  Isoglyphs-Regular.woff2  from the TTF
  Isoglyphs-Regular.ufo    derived copy for Glyphs / FontForge; not a source

Usage: uv run build/build_font.py
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pathops
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from glyphs import params as P  # noqa: E402

DICTIONARY = ROOT / "data" / "dictionary.json"
GLYPHS = ROOT / "glyphs"
DIST = ROOT / "dist"

FAMILY = "Isoglyphs"
STYLE = "Regular"
PS_NAME = f"{FAMILY}-{STYLE}"
SPACE_WIDTH = 250  # STIX Two Text's space
CU2QU_ERROR = 1.0  # max deviation, font units, when converting to quadratics


def load_dictionary() -> dict:
    return json.loads(DICTIONARY.read_text(encoding="utf-8"))


def font_version(data: dict) -> tuple[float, str]:
    """head.fontRevision and the name-table version string.

    Pre-release dictionary versions ("1.0.0-draft") build as 0.900 so no draft
    can be mistaken for the frozen 1.0 release.
    """
    version = data["version"]
    major, minor, *_ = version.split("-")[0].split(".")
    if "-" in version:
        rev = 0.9
    else:
        rev = int(major) + int(minor) / 1000
    return rev, f"Version {rev:.3f}; dictionary {version}"


def glyph_name(codepoint: str) -> str:
    return "uni" + codepoint.removeprefix("U+")


def load_glyph_module(entry_id: str):
    path = GLYPHS / f"{entry_id}.py"
    if not path.exists():
        raise SystemExit(f"missing glyph module: {path.relative_to(ROOT)}")
    spec = importlib.util.spec_from_file_location(f"glyphs.{entry_id}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def clean(path: pathops.Path) -> pathops.Path:
    """Remove overlaps; outer contours counter-clockwise (PostScript convention)."""
    out = pathops.Path()
    out.addPath(path)
    out.simplify(fix_winding=True, keep_starting_points=False, clockwise=False)
    return out


def record(path: pathops.Path) -> RecordingPen:
    pen = RecordingPen()
    path.draw(pen)
    return pen


def notdef() -> tuple[RecordingPen, int]:
    width = 500
    h = P.SQUARE
    y0 = P.AXIS - h / 2
    outer = pathops.Path()
    for x, y in ((50, y0), (450, y0), (450, y0 + h), (50, y0 + h)):
        (outer.lineTo if outer.points else outer.moveTo)(x, y)
    outer.close()
    inner = pathops.Path()
    w = 50
    for x, y in ((50 + w, y0 + w), (450 - w, y0 + w), (450 - w, y0 + h - w), (50 + w, y0 + h - w)):
        (inner.lineTo if inner.points else inner.moveTo)(x, y)
    inner.close()
    return record(clean(pathops.op(outer, inner, pathops.PathOp.DIFFERENCE))), width


def collect(data: dict) -> tuple[list[str], dict[int, str], dict[str, RecordingPen], dict[str, int]]:
    order = [".notdef", "space"]
    cmap = {0x20: "space"}
    outlines = {".notdef": notdef()[0], "space": RecordingPen()}
    advances = {".notdef": notdef()[1], "space": SPACE_WIDTH}
    for entry in data["entries"]:
        name = glyph_name(entry["codepoint"])
        g = load_glyph_module(entry["id"]).draw()
        order.append(name)
        cmap[ord(entry["glyph"])] = name
        outlines[name] = record(clean(g.path))
        advances[name] = g.advance
    return order, cmap, outlines, advances


def lsb(pen: RecordingPen) -> int:
    from fontTools.pens.boundsPen import BoundsPen

    bp = BoundsPen(None)
    pen.replay(bp)
    return round(bp.bounds[0]) if bp.bounds else 0


def ink_bounds(outlines: dict[str, RecordingPen]) -> tuple[int, int]:
    from fontTools.pens.boundsPen import BoundsPen

    lo, hi = 0, 0
    for pen in outlines.values():
        bp = BoundsPen(None)
        pen.replay(bp)
        if bp.bounds:
            lo, hi = min(lo, bp.bounds[1]), max(hi, bp.bounds[3])
    return int(lo // 1), int(-(-hi // 1))


def builder(data: dict, order, cmap, advances, outlines, is_ttf: bool) -> FontBuilder:
    rev, version_string = font_version(data)
    fb = FontBuilder(P.UPM, isTTF=is_ttf)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)

    if is_ttf:
        glyf = {}
        for name in order:
            tt = TTGlyphPen(None)
            outlines[name].replay(ReverseContourPen(Cu2QuPen(tt, CU2QU_ERROR, reverse_direction=False)))
            glyf[name] = tt.glyph()
        fb.setupGlyf(glyf)
    else:
        charstrings = {}
        for name in order:
            t2 = T2CharStringPen(advances[name], None)
            outlines[name].replay(t2)
            charstrings[name] = t2.getCharString()
        fb.setupCFF(PS_NAME, {"FullName": f"{FAMILY} {STYLE}", "version": f"{rev:.3f}"}, charstrings, {})

    fb.setupHorizontalMetrics({n: (advances[n], lsb(outlines[n])) for n in order})
    fb.setupHorizontalHeader(ascent=P.ASCENDER, descent=P.DESCENDER, lineGap=P.LINE_GAP)
    # Windows clips to the win metrics, so they must cover the ink; they do not
    # affect line spacing because USE_TYPO_METRICS is set.
    y_min, y_max = ink_bounds(outlines)
    win_ascent = max(P.ASCENDER, y_max)
    win_descent = max(-P.DESCENDER, -y_min)
    fb.setupNameTable({
        "copyright": "Copyright 2026 Boyan Angelov and the Isoglyphs contributors",
        "familyName": FAMILY,
        "styleName": STYLE,
        "uniqueFontIdentifier": f"{rev:.3f};NONE;{PS_NAME}",
        "fullName": f"{FAMILY} {STYLE}",
        "psName": PS_NAME,
        "version": version_string,
        "designer": "Boyan Angelov",
        "description": "Companion glyph font for the Isoglyphs notation. Redraws standard Unicode "
                       "code points only; pair it with a text face (designed against STIX Two Text).",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
                              "This license is available with a FAQ at: https://openfontlicense.org",
        "licenseInfoURL": "https://openfontlicense.org",
    }, mac=False)
    fb.setupOS2(
        sTypoAscender=P.ASCENDER,
        sTypoDescender=P.DESCENDER,
        sTypoLineGap=P.LINE_GAP,
        usWinAscent=win_ascent,
        usWinDescent=win_descent,
        sxHeight=P.X_HEIGHT,
        sCapHeight=P.CAP_HEIGHT,
        achVendID="NONE",
        fsType=0,
        fsSelection=0x40 | 0x80,  # REGULAR | USE_TYPO_METRICS
        usWeightClass=400,
        version=4,
    )
    fb.setupPost(isFixedPitch=0, underlinePosition=-125, underlineThickness=50)
    fb.font["head"].fontRevision = rev
    if is_ttf:
        # Smart dropout control, so thin strokes do not vanish at small sizes.
        prep = newTable("prep")
        prep.program = ttProgram.Program()
        prep.program.fromAssembly(["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"])
        fb.font["prep"] = prep
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    fb.font["OS/2"].recalcCodePageRanges(fb.font)
    return fb


def write_ufo(data: dict, order, cmap, advances, outlines, path: Path) -> None:
    import shutil

    import ufoLib2

    rev, version_string = font_version(data)
    ufo = ufoLib2.Font()
    info = ufo.info
    info.familyName, info.styleName = FAMILY, STYLE
    info.unitsPerEm = P.UPM
    info.ascender, info.descender = P.ASCENDER, P.DESCENDER
    info.xHeight, info.capHeight = P.X_HEIGHT, P.CAP_HEIGHT
    info.versionMajor, info.versionMinor = int(rev), round((rev % 1) * 1000)
    info.openTypeNameVersion = version_string
    info.openTypeNameLicenseURL = "https://openfontlicense.org"
    info.copyright = "Copyright 2026 Boyan Angelov and the Isoglyphs contributors"
    info.note = "Derived from glyphs/*.py by build/build_font.py. Edit the code, not this UFO."
    reverse = {v: k for k, v in cmap.items()}
    for name in order:
        g = ufo.newGlyph(name)
        g.width = advances[name]
        if name in reverse:
            g.unicodes = [reverse[name]]
        outlines[name].replay(g.getPen())
    ufo.glyphOrder = order
    if path.exists():
        shutil.rmtree(path)
    ufo.save(path)


def main() -> int:
    data = load_dictionary()
    order, cmap, outlines, advances = collect(data)
    DIST.mkdir(exist_ok=True)

    otf = DIST / f"{PS_NAME}.otf"
    builder(data, order, cmap, advances, outlines, is_ttf=False).save(otf)
    ttf = DIST / f"{PS_NAME}.ttf"
    builder(data, order, cmap, advances, outlines, is_ttf=True).save(ttf)
    woff2 = DIST / f"{PS_NAME}.woff2"
    font = TTFont(ttf)
    font.flavor = "woff2"
    font.save(woff2)
    write_ufo(data, order, cmap, advances, outlines, DIST / f"{PS_NAME}.ufo")

    for f in (otf, ttf, woff2):
        print(f"{f.relative_to(ROOT)}: {f.stat().st_size:,} bytes")
    print(f"{len(order) - 2} glyphs + .notdef + space")
    return 0


if __name__ == "__main__":
    sys.exit(main())

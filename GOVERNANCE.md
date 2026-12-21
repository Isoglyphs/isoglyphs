# Governance

> Draft. The full change process (issue templates, comment periods, versioning
> rules) is written in milestone 6. This file records decisions already made.

## Confusability threshold

`tools/confusability.py` rasterises every glyph at 12 px and 48 px and compares
each pair within a visual group (circled, squared, arrows) by IoU of the
binarised bitmaps. **CI fails if any within-group pair in the Isoglyphs
font has IoU above 0.70, at either size.**

Set on 2026-10-06 from these numbers (worst within-group pair, IoU at 12 px).

Baseline for fallback fonts with the book's original code points (commit 6b52c72):

| Font | Circled | Squared | Arrows |
|---|---|---|---|
| STIX Two Math | 0.68 | 0.97 | 0.77 |
| Noto Sans Math | 0.93 | 0.64 | 0.55 |
| DejaVu Sans | 0.85 | 0.79 | 0.50 |

With the current code points (after ∧→△, ⊠→⬓, ⤳→↝, ⇠→⇢):

| Font | Circled | Squared | Arrows |
|---|---|---|---|
| Isoglyphs, first drawing pass | 0.74 | 0.80 | 0.55 |
| **Isoglyphs, when the threshold was set** | **0.65** | **0.67** | **0.55** |
| STIX Two Math | 0.68 | 0.97 | 0.77 |
| Noto Sans Math | 0.93 | 0.64 | 0.64 |
| DejaVu Sans | 0.85 | 0.60 | 0.67 |

0.70 is below each fallback font's worst pair overall (0.97, 0.93, 0.85) and
leaves a small margin above the current font. A change that pushes any pair
over it needs a redesign or an explicit, recorded decision to move the
threshold.

Known caveats:

- IoU favours thin, sparse glyphs, so cross-font comparisons flatter the
  light math fonts. SSIM is reported alongside it.
- The threshold covers pairs within a group only. The highest cross-group
  pair is ⓘ information / ■ black box (0.73 at 12 px): two solid shapes.
- This automated check stands in for the human glyph-discrimination test in
  the planned reader study; it does not replace it.

## fontbakery exceptions

Checks excluded in `fontbakery.yml`, each with its reason there:
`whitespace_glyphs`, `contour_count`, `gpos_kerning_info`, `linegaps`,
`math_signs_width`. All follow from this being a companion symbol font
rather than a text face.

# Accessibility

Isoglyphs are standard Unicode characters. Screen readers
announce them by their Unicode names ("circled times", "rightwards dashed
arrow"), not by the concepts they stand for ("fragile", "delay"). The
conventions below make the concept available wherever the format allows it.

## The pairing rule

On a glyph's first use in a text, the term appears in the prose next to it:

> the project started to be under risk (fragile ⊗)

This is part of the notation itself (see the chapter "A Metalanguage"), and it
is also the one convention that works in every format, including plain text
and print.

## HTML

Mark up each glyph as an image with the concept as its label:

```html
<span class="iso" role="img" aria-label="fragile">⊗</span>
```

- `role="img"` with `aria-label` makes screen readers announce "fragile, image"
  instead of the Unicode name.
- `class="iso"` sets the glyph in the companion font
  (`integrations/isoglyphs.css`).
- The label is the dictionary `term` (for terms with a slash, such as
  "stock / flow", use the full term).
- Copy and paste still gives the plain Unicode character, so the text stays
  searchable.

A full example: [`integrations/examples/example.html`](integrations/examples/example.html).

## Markdown and Obsidian

Markdown has no place for an accessible label, so documents carry the plain
glyphs. With `isoglyphs.css` enabled as an Obsidian CSS snippet the glyphs
render in the companion font, but **screen readers will read the Unicode
names**. Follow the pairing rule so the concept is always in the text nearby.

Example: [`integrations/examples/example.md`](integrations/examples/example.md).

## PDF (XeLaTeX / tectonic)

`integrations/isoglyphs.sty` maps each code point to the companion font.
The PDF keeps the standard Unicode characters, so text extraction and search
work. `\isopair{fragile}` prints "fragile (⊗)" for a first use.

## Tooling

`data/dictionary.json` is the lookup from glyph to term. A remark or pandoc
filter could add the `aria-label` markup automatically from it; that is out
of scope for v1.0.

## Known limits

- Without the companion font, some glyphs are missing from common fonts:
  ⓘ, ⫯, ⧉, ⧈ and ⟡ are absent from DejaVu Sans, and ⓘ from Noto Sans Math.
  Browsers usually find another system font that has them, but not always.
- Colour is never used to carry meaning; every distinction is in the shape.

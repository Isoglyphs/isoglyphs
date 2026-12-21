# Contributing to Isoglyphs

Contributions are welcome: new entries, glyph drawings, definition changes, worked glosses and fixes.

- **Propose a change** by opening an issue. State the concept, a standard Unicode code point (no Private Use Area), a sketch or SVG, your reasoning, the related entries and the glyphs it might be confused with. You don't need to write code; a maintainer can turn an SVG into a glyph module.
- **Share a worked gloss** with the "worked gloss" issue template.
- **Open a pull request** from a fork. Glyphs are code in `glyphs/`; see [README.md](README.md#building) for the build. CI checks the dictionary, the confusability of the glyphs, fontbakery and the generated pages.
- **How decisions are made:** [GOVERNANCE.md](GOVERNANCE.md). Adding a concept is easier than changing a glyph readers already know.

By contributing you agree that font and code contributions are licensed under the SIL Open Font License 1.1 (`OFL.txt`) and dictionary contributions under CC BY 4.0 (`LICENSE-DATA`).

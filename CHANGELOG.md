# Changelog

The dictionary (`data/dictionary.json`) and the font share one version number.
A major version may require readers to learn new symbols; minor versions add
entries or revise definitions and rationales; patch versions fix drawings or
metadata without changing meanings. Each release is tagged `vX.Y.Z` and archived
with a persistent identifier (Zenodo DOI).

## Unreleased

- Website: a page for the glossing skill (`docs/agent.html`, built by
  `build/build_skill.py`) with a self-contained download, and the preprint cited
  on every page. No change to the font or dictionary.
- ⇀ causal, ⇌ homeostasis, ↝ learning / adaptation: longer arrow heads that start
  earlier on the shaft. The harpoon barbs are shallower and the learning head is
  wider than the swing of its wave. Drawing change only, no change in meaning.

- ⊙ observer: the two lids are now one closed outline, so they meet in true
  points instead of leaving a notch at each corner.
- Editor (`docs/editor.html`, built by `build/build_editor.py`): write prose and
  insert isoglyphs with a `:` menu or a palette, check the pairing rule, and
  export plain text or accessible HTML. No change to the font or dictionary.
- Learning page (`docs/learn.html`, built by `build/build_learn.py`): drills for
  glyph → term, term → glyph and definition → glyph, with look-alike choices,
  spaced repetition and a CSV log of answers.
- Explorer and editor use a plain system-font style; the explorer fits the
  window on desktop.
- First-visit tour on each page (`build/tour.py`), with a Tour button to replay it.
- README screenshots and walkthrough clips in `docs/media/`, recorded by
  `tools/record_media.py`.

## 1.0.0 (2026-11-11)

First release.

Revised before publication (2026-12-08): ⊕ complex system redrawn with a
hairline plus that stops short of the ring. The earlier heavy plus joined to
the ring resembled the sun cross used as a white-supremacist symbol. Same
code point and meaning; the version stays 1.0.0 until publication.

- Dictionary of 32 entries in nine families, each with glyph, Unicode code point,
  term, definition, design rationale and `connected_to` relations.
- Isoglyphs Regular companion font (OTF, TTF, WOFF2, UFO) redrawing all 32 code
  points. Highest within-group similarity 0.667 IoU at 12 px (threshold 0.70,
  see GOVERNANCE.md).
- Integrations for the web, Obsidian and XeLaTeX / tectonic.
- Confusability reports against STIX Two Math, Noto Sans Math and DejaVu Sans.
- Reader's cheat sheet (`cheatsheet/isoglyphs_cheatsheet.pdf`).
- Agentic glossing skill (`skills/isoglyphs-gloss/`).
- Code-point changes made before this release are listed in `data/deprecated.json`.
- Revised before publication (2026-11-12), after review comments: the
  definitions of ⊜ requisite variety (now a concept, the match between regulator
  and disturbance variety) and ⊓ constraint (now set against variety).
  The glossing skill now covers setting up the font for each output format,
  pairing with the short form of a term, the nine families, and the paper's
  second worked case.
- Revised before publication (2026-12-04): shorter terms for ⊜ requisite
  variety, ⇀ causal relation, ∷ decentralisation and ⊤ centralised control;
  each entry now names the source works behind its concept (`sources`, with
  `data/sources.bib`); an interactive dictionary explorer (`docs/`), notes for
  teachers (`TEACHING.md`) and an issue template for proposing worked glosses.
  The supplementary tables for the paper are no longer part of the repository.

# Isoglyphs

An open companion font and versioned dictionary for **Isoglyphs**, a notation of 32 glyphs used inline in prose for cybernetic and complex-systems concepts (feedback loop ↺, delay ⇢, black box ■, …). The notation comes from the chapter "A Metalanguage" in Boyan Angelov's *Study of Progress*, where the dictionary is framed as a metalanguage for complexity. The name pairs *iso* ("same") with *glyph*: the same mark for the same pattern, in any domain.

## Cite

> Angelov, B., & Espinosa, A. (2026). *Reading in Systems: An Inline Glyph Notation for Recognising Structure Across Domains* (Version 1.0.0) [Preprint]. Zenodo. <https://doi.org/10.5281/zenodo.24978653>

## About

The font redraws existing standard Unicode code points (no Private Use Area), so text stays readable, searchable and copy-pasteable without it.

**Status:** version 1.0.0. All 32 glyphs are drawn. See [`specimen/index.html`](specimen/index.html) and [`specimen/specimen.pdf`](specimen/specimen.pdf), and [CHANGELOG.md](CHANGELOG.md) for releases.

## Interactive explorer

[`docs/index.html`](docs/index.html) is an interactive page for exploring the dictionary: a map of all 32 glyphs grouped by family, a searchable dictionary table, and a timeline of the works that define each concept. Select a glyph to see its definition, the reasoning behind its shape, an example of first use and its source with a link to the publisher's record.

![Walkthrough: selecting glyphs on the map, searching the dictionary and opening the sources timeline (recorded before 2026-12-23, when the explorer still showed relations between entries)](docs/media/explorer.gif)

[Video (MP4)](docs/media/explorer.mp4) · [Screenshot](docs/media/explorer.png)

The page is generated from the data and has no external dependencies, so it also works when opened straight from disk. Each page opens with a short tour on the first visit; the **Tour** button replays it.

![The first-visit tour, pointing at the map](docs/media/tour.png)

Rebuild it with `uv run build/build_site.py`. It is served by GitHub Pages at <https://isoglyphs.github.io/isoglyphs/>.

## Editor

[`docs/editor.html`](docs/editor.html) is a writing page for prose with isoglyphs. Type `:` and part of a term (`:feed`) to pick a glyph from a menu, or click one in the palette. Glyphs go in as "(↺)"; with <kbd>Shift</kbd> they are paired with their term, "(feedback loop ↺)", the form from [ACCESSIBILITY.md](ACCESSIBILITY.md). A side panel shows the definition of the glyph at the cursor, flags a first use that has no term next to it (the pairing rule), and offers to gloss dictionary terms already in the text. Text is copied as plain Unicode (also valid Markdown) or as HTML with the markup from [ACCESSIBILITY.md](ACCESSIBILITY.md). The draft is kept in the browser's local storage. Rebuild it with `uv run build/build_editor.py`; with Pages enabled it is served at <https://isoglyphs.github.io/isoglyphs/editor.html>.

![Walkthrough: typing :feed and :del to pair glyphs with their terms, inserting from the palette, and glossing a suggested term](docs/media/editor.gif)

[Video (MP4)](docs/media/editor.mp4) · [Screenshot](docs/media/editor.png)

## Learning

[`docs/learn.html`](docs/learn.html) teaches the glyphs by practice, with three drills: name the glyph, find the glyph, and match a definition to its glyph. Wrong choices come from the same look-alike group and family first, so practice trains the distinctions that are easiest to miss. Glyphs can be shown large or at text size, and spaced repetition brings weaker glyphs back more often. Every answer (target, choices, answer, response time) is kept in the browser and can be downloaded as CSV; nothing is sent anywhere. Rebuild it with `uv run build/build_learn.py`; with Pages enabled it is served at <https://isoglyphs.github.io/isoglyphs/learn.html>.

![Walkthrough: answering name-the-glyph and find-the-glyph questions, including a look-alike mistake shown side by side](docs/media/learn.gif)

[Video (MP4)](docs/media/learn.mp4) · [Screenshot](docs/media/learn.png)

The screenshots and clips are recorded from the built pages with `uv run --group media tools/record_media.py` (needs Chrome and ffmpeg).

## Data

`data/dictionary.json` is the source of truth: glyph, code point, term, definition, family, `connected_to` relations and the `sources` that define each concept (full references in `data/sources.bib`).

```sh
uv sync
uv run tools/validate_dictionary.py          # schema check + reports/relations.md
uv run tools/validate_dictionary.py --strict # also fail on relation asymmetries
```

## Confusability

See [the similarity reports](reports/) for the measured results.

`tools/confusability.py` rasterises every glyph at 12 px and 48 px and compares each pair (IoU of binarised bitmaps, SSIM of greyscale). The baseline uses pinned open fallback fonts (STIX Two Math, Noto Sans Math, DejaVu Sans), fetched by SHA-256:

```sh
uv run tools/fetch_fonts.py
uv run tools/confusability.py --baseline --font dist/Isoglyphs-Regular.otf --threshold 0.70
```

This writes the CSV, summary and heatmaps in `reports/`. The threshold applies
to IoU for glyph pairs within the same visual group in Isoglyphs at both sizes.

## Reading and glossing

Use the [teaching guide](TEACHING.md) to practise glossing a transboundary dam and an emergency department.

- **Cheat sheet:** [`cheatsheet/isoglyphs_cheatsheet.pdf`](cheatsheet/isoglyphs_cheatsheet.pdf), one A4 page with every glyph, its term and definition, and the pairing rule. Keep it at hand while reading a glossed text.
- **Glossing rules:** the first time a glyph appears in a text it stands next to its term ("balancing feedback (homeostasis ⇌)"); after that it can appear alone. Pair it again at the start of each chapter.
- **AI-assisted glossing:** [`skills/isoglyphs-gloss/SKILL.md`](skills/isoglyphs-gloss/SKILL.md) is an agentic skill (plain Markdown with YAML front matter, usable by Claude Code, Codex and similar tools) that glosses a text with the dictionary and returns the glossed text with a table defending each gloss. Use it only where the model knows the text's domain well. The website's Agent skill page (`docs/agent.html`) offers it as a self-contained download.

## Versions and releases

The dictionary and the font share one version number: `version` in `data/dictionary.json`, which `build/build_font.py` writes into the font (`Version 1.000; dictionary 1.0.0`) and `pyproject.toml` repeats. A major release may require readers to learn new symbols, so it is reserved for changes to glyphs or meanings. Every release is tagged (`vX.Y.Z`), recorded in [CHANGELOG.md](CHANGELOG.md) and archived with a persistent identifier (Zenodo DOI, configured in `.zenodo.json`). How to cite: [`CITATION.cff`](CITATION.cff).

## Using the font

- **Web:** link [`integrations/isoglyphs.css`](integrations/isoglyphs.css) (the font is embedded) and put `"Isoglyphs"` first in your font stack, or use the `.iso` class. `unicode-range` limits it to the 32 dictionary characters.
- **Obsidian:** copy the same CSS file to `<vault>/.obsidian/snippets/` and enable it.
- **XeLaTeX / tectonic / pandoc:** `\usepackage{isoglyphs}` with [`integrations/isoglyphs.sty`](integrations/isoglyphs.sty) and `dist/Isoglyphs-Regular.otf` where TeX can find it. `\isopair{fragile}` prints "fragile (⊗)".
- **Accessibility:** see [ACCESSIBILITY.md](ACCESSIBILITY.md).

## Building

```sh
uv sync
uv run tools/fetch_fonts.py           # pinned fallback + reference fonts
uv run build/build_font.py            # dist/: OTF, TTF, WOFF2, UFO
uv run build/build_specimen.py        # specimen/index.html
uv run build/build_integrations.py    # integrations/, data/dictionary.md
uv run build/build_specimen_pdf.py    # specimen/specimen.pdf (needs pandoc + tectonic)
uv run build/build_cheatsheet.py      # cheatsheet/isoglyphs_cheatsheet.pdf (needs tectonic)
uv run build/build_site.py            # docs/: interactive explorer (GitHub Pages)
uv run build/build_editor.py          # docs/editor.html: writing page (after build_site.py)
uv run build/build_learn.py           # docs/learn.html: learning drills (after build_site.py)
uv run build/build_skill.py           # docs/agent.html and docs/skill/: the glossing skill
```

## Licences

- Font: SIL Open Font License 1.1 (`OFL.txt`), no Reserved Font Name
- Dictionary data and definitions: CC BY 4.0 (`LICENSE-DATA`)

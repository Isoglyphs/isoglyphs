---
name: isoglyphs-gloss
description: Gloss a text with Isoglyphs, the inline glyph notation for cybernetic and systems structure. Use when asked to gloss, annotate or mark up a passage, article, lecture text or chapter with isoglyphs, to check an existing gloss against the pairing rule, or to set up the Isoglyphs font so a glossed text displays properly (Obsidian, web, Typst, LaTeX, Word). Reads the dictionary from data/dictionary.json in the Isoglyphs repository.
---

# Isoglyphs glossing

Glossing a text means placing isoglyphs inline in the prose, next to the passages
where a cybernetic structure is at work, so that a reader can recognise the same
structure across texts from different fields. The glosser adds a layer of claims
about structure on top of the text. The text itself stays as written.

This skill lets an AI model act as the glosser. Use it only when the model knows the
domain of the text well enough to defend each reading. If it doesn't, say so and
gloss only what you are sure of, or decline.

A gloss is one observer's reading. No gloss is neutral, and another glosser may
focus on a different structure in the same passage. That is expected: the gloss
table (see Output) is there so a human can check and dispute each reading.

## The dictionary

The dictionary is `data/dictionary.json` in this repository. It is the only source of
glyphs. Load it before glossing and use, for each entry:

- `glyph`: the character to insert (a standard Unicode code point; never substitute
  a look-alike character)
- `term`: the words for the first pairing. Some terms give alternatives or a longer
  form ("signal / measurement", "black box system", "path dependence / hysteresis").
  Pair with the alternative or short form that fits the passage: "(signal ∡)",
  "(black box ■)",
  "(path dependence ⋔)".
- `definition`: the meaning. Gloss only when the passage fits the definition in its
  technical sense, not just the everyday sense of the word ("homeostasis" means a
  system kept within tolerance by balancing feedback, not any calm period)
- `family` and `connected_to`: how entries relate (larger, smaller, siblings)

The 32 entries fall into nine families, each making a different kind of claim:

| Family | Glyphs | Claim |
|:--|:--|:--|
| atomic relations | ⇀ ⇢ | how one thing affects another |
| structures and dynamics | ↺ ⇊ ⇈ △ ↷ ⇌ ↝ ⟡ ⋔ | how links are arranged and how the whole behaves |
| response stances | ⊗ ⊡ ⊛ ◡ | how a system reacts to stress |
| organisational forms | ∷ ⊤ | how control is set up |
| architectural elements | ⫯ ⧉ ⊜ ◎ ∡ ⓘ ∿ ⊓ ⬓ | the elements of control |
| epistemic stances | □ ■ | what the observer can see |
| distinctions | ⊙ ⬚ | the observer and the boundary they draw |
| structural part | ⧈ | a subsystem |
| root | ⊕ | the complex system all other entries belong to |

Use only glyphs that are in the dictionary. The readable table is `data/dictionary.md`,
and the one-page reader's cheat sheet is `cheatsheet/isoglyphs_cheatsheet.pdf`.

## Rules

1. **Pairing rule.** The first time a glyph appears in a text, put it next to its term.
   - If the text doesn't name the structure, add the term and glyph in parentheses
     after the passage: "whatever the seasonal changes of the Nile (homeostasis ⇌)".
   - If the text already uses the term, add only the glyph after it: "fragile (⊗)",
     "Information (ⓘ)".
2. **Later uses.** After the first pairing, the glyph can appear alone: "(⇌)".
3. **Long texts.** Pair each glyph again at the start of every new chapter or major
   section, so the meaning is re-established.
4. **Combinations.** Glyphs can stand together when a passage shows more than one
   structure at once, for example "∷ ↺" for a decentralised system with feedback.
   Keep combinations short; two glyphs is usually enough.
5. **Defend every gloss.** A gloss is an interpretative claim. Make it only if you can
   say in words why the passage shows that structure. If you can't, leave it out.
6. **Gloss sparingly.** Gloss the passages that carry the structure of the account,
   not every sentence. The aim is to attenuate the text's detail to its main
   structural patterns, so too many glosses defeat the purpose.
7. **Observer glyphs are about the view, not the system.** ⊙ observer, ⬚ boundary,
   □ white box and ■ black box say what the observer can see or where they drew the
   line. Use them when the text is about access, knowledge or framing, not to describe
   how the system behaves.
8. **Don't edit the prose.** Insert glyphs (and first-use terms) only. Don't reword,
   correct or summarise the text.

## Procedure

1. Load `data/dictionary.json`.
2. Read the whole text first. Note the structures it describes, paragraph by paragraph.
3. For each candidate gloss, check the definition and the `connected_to` relations.
   Prefer the most specific entry that fits (for example ⇊ attenuation rather than the
   general ⇀ causal).
4. Insert the glosses, applying the pairing rule in reading order.
5. Check the result: every glyph is from the dictionary, every glyph's first use is
   paired with its term, and no prose was changed apart from the insertions.
6. If the glossed text is going to be displayed or published, set up the font for
   its format (next section).

## Setting up the font

The glyphs are standard Unicode, so a glossed text is readable in any font that has
them. Common fonts lack some of them, though, and draw look-alikes (the circled
⊕ ⊗ ⊛ ⊙ ⊜, or □ white box and ⊡ robust) almost the same. The companion font,
Isoglyphs Regular in `dist/` (OTF, TTF, WOFF2), redraws all 32 so they are easy to
tell apart. Use it only for the glyphs; the body text keeps its own font.

When the user wants the glossed text shown or published, set the font up for the
output format:

- **Obsidian (Markdown notes):** copy `integrations/isoglyphs.css` to
  `<vault>/.obsidian/snippets/` and enable it under Settings > Appearance >
  CSS snippets. The font is embedded in the CSS.
- **Web (HTML):** link `integrations/isoglyphs.css` and put `"Isoglyphs"` first in
  the font stack, or use the `.iso` class. Its `unicode-range` limits the font to the
  32 dictionary code points, so all other text falls through to the next font. For
  screen readers, mark each glyph with its term:
  `<span class="iso" role="img" aria-label="fragile">⊗</span>`.
- **Typst (also pandoc to Typst):** pass `--font-path <repo>/dist` to
  `typst compile`, and route only the dictionary glyphs to the font with a show rule
  generated from the dictionary, so it can't drift from it:

  ```sh
  python3 - data/dictionary.json > glyphs.typ <<'PY'
  import json, sys
  chars = "".join(e["glyph"] for e in json.load(open(sys.argv[1]))["entries"])
  print(f'#show regex("[{chars}]"): set text(font: "Isoglyphs")')
  PY
  ```

  With pandoc, add it via `--include-in-header=glyphs.typ`. In a hand-written `.typ`
  file, paste the rule at the top of the document (a show rule inside an
  `#include`d file only applies within that file).
- **LaTeX (XeLaTeX, tectonic, pandoc to PDF via LaTeX):** `\usepackage{isoglyphs}`
  with `integrations/isoglyphs.sty`, and `dist/Isoglyphs-Regular.otf` where TeX can
  find it. `\isopair{fragile}` prints the first-use pairing "fragile (⊗)".
- **Word, LibreOffice, Pages and other desktop apps:** install
  `dist/Isoglyphs-Regular.otf` (on macOS, double-click it and choose Install Font, or
  copy it to `~/Library/Fonts`), then set the glyphs, not the body text, in Isoglyphs.
  A file sent to someone without the font falls back to their system fonts.
- **Google Docs, email and plain text:** custom fonts can't be loaded, so the glyphs
  show in a fallback font. The text still works because of the pairing rule; point
  readers to the cheat sheet, or send a PDF built with the font.

Screen readers read glyphs by their Unicode names ("circled times" for ⊗), which is
one more reason never to skip the first-use pairing.

## Output

Return two things:

1. **The glossed text**, in the same format as the input (Markdown stays Markdown).
2. **A gloss table**, one row per gloss: glyph, the passage it marks (a short quote),
   and the reading in one sentence, the words that defend the claim. Mark any gloss
   you are unsure of as tentative, so a human glosser can check it.

## Examples

See [the worked cases in the teaching guide](../../TEACHING.md) for paired
glosses, rationale tables, and alternative interpretations.

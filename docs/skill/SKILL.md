---
name: isoglyphs-gloss
description: Gloss a text with Isoglyphs, the inline glyph notation for cybernetic and systems structure. Use when asked to gloss, annotate or mark up a passage, article, lecture text or chapter with isoglyphs, to check an existing gloss against the pairing rule, or to set up the Isoglyphs font so a glossed text displays properly (Obsidian, web, Typst, LaTeX, Word). Reads the dictionary from data/dictionary.json bundled with the skill.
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

The dictionary is `data/dictionary.json` in this skill's folder
(all paths here are relative to that folder). It is the only source of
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
- **Typst (also pandoc to Typst):** pass `--font-path <skill folder>/dist` to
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

See [the worked cases in the teaching guide](TEACHING.md) for paired
glosses, rationale tables, and alternative interpretations.

## Appendix: the dictionary

If `data/dictionary.json` is not available, use this table.

Version 1.0.0 · 32 entries · CC BY 4.0 · source: Boyan Angelov, Study of Progress, chapter 'A Metalanguage' (dictionary table) and Appendix (Connected to relations)

<!-- Generated by build/build_integrations.py from data/dictionary.json. Do not edit by hand. -->

| Glyph | Term | Code point | Family | Definition | Connected to | Source |
|---|---|---|---|---|---|---|
| ⊕ | **complex system** | U+2295 | root | A system whose macroscopic behaviour arises from the interactions of many parts and cannot be inferred by studying the parts in isolation. | smaller: ⧈ subsystem, ⬚ boundary, ⊙ observer, □ white box system, ■ black box system, ↺ feedback loop, ⟡ self-organization, △ emergence, ↷ tipping point, ⋔ path dependence / hysteresis, ⇌ homeostasis, ⇊ attenuation, ⇈ amplification, ↝ learning / adaptation, ⊗ fragile, ⊡ robust, ⊛ antifragile, ◡ resilience, ⫯ control lever, ⊜ requisite variety, ∡ signal / measurement, ◎ goal, ⓘ information, ∿ noise, ⧉ variety, ⊓ constraint, ⬓ stock / flow, ∷ decentralisation, ⊤ centralised control, ⇀ causal relation, ⇢ delay | Simon 1962 |
| ⊓ | **constraint** | U+2293 | architectural elements | A limit that rules out some of the states a system could otherwise occupy. Variety counts the states that remain possible, and a constraint is what removes the others. | larger: ⊕ complex system, ⧉ variety; siblings: ⇊ attenuation, ⬚ boundary | Ashby 1956 |
| ⫯ | **control lever** | U+2AEF | architectural elements | A point in a system where deliberate intervention can shift its behaviour, with effects ranging from cosmetic to transformational depending on where the lever sits. | larger: ⊕ complex system; siblings: ∡ signal / measurement, ◎ goal, ⊜ requisite variety | Meadows 1999 |
| ◎ | **goal** | U+25CE | architectural elements | The state or trajectory a system is steered toward, whether designed in by its makers or emergent from its dynamics. | larger: ⊕ complex system; siblings: ⫯ control lever, ∡ signal / measurement, ⊜ requisite variety; smaller: ⇌ homeostasis | Rosenblueth et al. 1943 |
| ⓘ | **information** | U+24D8 | architectural elements | Anything that reduces the receiver's uncertainty about a system, or changes its expectation of what comes next. | larger: ⊕ complex system; siblings: ∡ signal / measurement, ∿ noise, ⇊ attenuation, ⧉ variety, ↝ learning / adaptation | Shannon 1948 |
| ∿ | **noise** | U+223F | architectural elements | Variation in a signal that obscures rather than informs, raising the receiver's uncertainty rather than reducing it. The “fog of war” affecting information flows adversely. | larger: ⊕ complex system; siblings: ⓘ information, ∡ signal / measurement, ⧉ variety, ⇢ delay | Shannon 1948 |
| ⊜ | **requisite variety** | U+229C | architectural elements | The match between the variety of a regulator and the variety of the disturbances it has to handle. By Ashby's law, a regulator without this match cannot keep the system within bounds. | larger: ⊕ complex system, ⧉ variety; siblings: ⫯ control lever, ◎ goal; smaller: ⇊ attenuation, ⇈ amplification | Ashby 1956 |
| ∡ | **signal / measurement** | U+2221 | architectural elements | An observation extracted from a system, made informative by being read against expected variation. | larger: ⊕ complex system; siblings: ⫯ control lever, ◎ goal, ⓘ information, ∿ noise, ⇊ attenuation, ⧉ variety | Shannon 1948 |
| ⬓ | **stock / flow** | U+2B13 | architectural elements | An accumulation (stock) and the rate at which it fills or drains (flow); the basic building blocks of system dynamics. | larger: ⊕ complex system; siblings: ⇢ delay, ↺ feedback loop, ⇌ homeostasis | Meadows 2008 |
| ⧉ | **variety** | U+29C9 | architectural elements | The number of distinguishable states a system can occupy; the measure of how much a regulator must match to control it. | larger: ⊕ complex system; siblings: ⓘ information, ∡ signal / measurement, ∿ noise; smaller: ⇊ attenuation | Ashby 1956 |
| ⇀ | **causal relation** | U+21C0 | atomic relations | A directed influence relation between two parts of a system, where a change in one produces a change in the other. | larger: ↺ feedback loop, ⊕ complex system; smaller: ⇢ delay | Meadows 2008 |
| ⇢ | **delay** | U+21E2 | atomic relations | The gap in time between a cause and its effect, often the source of misjudgement when systems are read as if they responded instantly. | larger: ⇀ causal relation, ↺ feedback loop, ⊕ complex system; siblings: ∿ noise, ↷ tipping point | Forrester 1971 |
| ⬚ | **boundary** | U+2B1A | distinctions | The distinction that separates a system from its environment and/or another system; every system claim presupposes a choice of where the inside ends. | larger: ⊕ complex system; siblings: ⊙ observer, ⧈ subsystem, ∷ decentralisation, ⊓ constraint | Spencer-Brown 1969 |
| ⊙ | **observer** | U+2299 | distinctions | The position from which a system is distinguished, measured, and described; what counts as signal, boundary, or goal depends on who is observing and from where. | larger: ⊕ complex system; siblings: ∡ signal / measurement, □ white box system, ■ black box system, ⧉ variety, ⬚ boundary | von Foerster 2003 |
| ■ | **black box system** | U+25A0 | epistemic stances | A system whose internal workings are not accessible to the observer, so that its behaviour can only be inferred from inputs and outputs. | larger: ⊕ complex system; siblings: □ white box system, ⊙ observer | Ashby 1956 |
| □ | **white box system** | U+25A1 | epistemic stances | A system whose internal workings are accessible to the observer, so that its behaviour can be explained by reference to its parts. By definition, emergent properties also become apparent. | larger: ⊕ complex system; siblings: ■ black box system, ⊙ observer | Ashby 1956 |
| ⊤ | **centralised control** | U+22A4 | organisational forms | A structure in which authority concentrates at a single point and propagates downward through subordinate units; the organisational opposite of decentralized governance. | larger: ⊕ complex system; siblings: ∷ decentralisation, ⫯ control lever, ◎ goal | Beer 1972 |
| ∷ | **decentralisation** | U+2237 | organisational forms | An organisational form in which decisions, control, and influence are distributed across many nodes rather than concentrated in a single hierarchy. | larger: ⊕ complex system; siblings: ⧈ subsystem, ↝ learning / adaptation, ⊤ centralised control; smaller: ↺ feedback loop | Ostrom 1990 |
| ⊛ | **antifragile** | U+229B | response stances | A system that gains from disorder, improving its capacity in response to controlled exposure to volatility, errors, or stress. | larger: ⊕ complex system; siblings: ⊗ fragile, ⊡ robust; smaller: ↝ learning / adaptation | Taleb 2012 |
| ⊗ | **fragile** | U+2297 | response stances | A system that breaks under volatility, errors, or stress, losing capacity rather than maintaining or gaining it. | larger: ⊕ complex system; siblings: ⊡ robust, ⊛ antifragile, ↷ tipping point | Taleb 2012 |
| ◡ | **resilience** | U+25E1 | response stances | A system's capacity to absorb disturbance and reorganize while retaining its essential function and identity, as distinct from merely resisting it. | larger: ⊕ complex system; siblings: ⊡ robust, ⊛ antifragile, ⇌ homeostasis | Holling 1973 |
| ⊡ | **robust** | U+22A1 | response stances | A system that resists volatility, errors, or stress without losing capacity, but also without improving. | larger: ⊕ complex system; siblings: ⊗ fragile, ⊛ antifragile, ◡ resilience; smaller: ⇌ homeostasis | Taleb 2012 |
| ⧈ | **subsystem** | U+29C8 | structural part | A part of a larger system that itself has system-like structure and behaviour, often with its own internal feedback and goals. | larger: ⊕ complex system; siblings: ∷ decentralisation | Miller 1965 |
| ⇈ | **amplification** | U+21C8 | structures and dynamics | The increase of variety or signal so that a small regulating action can act on a large system; the inverse of attenuation. This is like a lever used on a tipping point. | larger: ⊕ complex system, ⧉ variety, ⊜ requisite variety; siblings: ⇊ attenuation, ∡ signal / measurement | Beer 1979 |
| ⇊ | **attenuation** | U+21CA | structures and dynamics | The reduction of variety in a signal or system before it interacts with another, so that the receiver can absorb what arrives. This is the saving mechanism when dealing with complexity. | larger: ⊕ complex system, ⧉ variety, ⊜ requisite variety; siblings: ⇈ amplification, ⓘ information, ∡ signal / measurement, ∿ noise | Beer 1979 |
| △ | **emergence** | U+25B3 | structures and dynamics | A property of the whole that is absent from any of its parts, arising from how the parts interact. | larger: ⊕ complex system; siblings: ↷ tipping point, ⟡ self-organization | Anderson 1972 |
| ↺ | **feedback loop** | U+21BA | structures and dynamics | A circular causal arrangement in which a system's output is routed back as one of its inputs; reinforcing loops amplify trends, balancing loops counteract them. | larger: ⊕ complex system, ∷ decentralisation; smaller: ⇀ causal relation, ⇢ delay, ⇌ homeostasis, ↷ tipping point, ↝ learning / adaptation | Meadows 2008 |
| ⇌ | **homeostasis** | U+21CC | structures and dynamics | A system's maintenance of an internal state within tolerable bounds despite external perturbations, achieved by balancing feedback. | larger: ⊕ complex system, ↺ feedback loop, ◎ goal, ⊡ robust; siblings: ⬓ stock / flow, ◡ resilience | Cannon 1929 |
| ↝ | **learning / adaptation** | U+219D | structures and dynamics | A system's modification of its own structure or behaviour in response to information about its environment, so that future performance differs from past. | larger: ⊕ complex system, ⊛ antifragile, ↺ feedback loop, ⟡ self-organization; siblings: ⓘ information, ∷ decentralisation | Ashby 1952 |
| ⋔ | **path dependence / hysteresis** | U+22D4 | structures and dynamics | The dependence of a system's present state on its particular history, such that outcomes cannot be reversed simply by reversing the cause. | larger: ⊕ complex system; siblings: ↷ tipping point, ⇢ delay, ⊗ fragile | Arthur 1989 |
| ⟡ | **self-organization** | U+27E1 | structures and dynamics | The arising of ordered structure from local interactions among parts, without a central designer or top-down plan. | larger: ⊕ complex system; siblings: △ emergence, ↺ feedback loop; smaller: ↝ learning / adaptation, ∷ decentralisation | von Foerster 1960 |
| ↷ | **tipping point** | U+21B7 | structures and dynamics | A threshold beyond which a small additional perturbation flips a system into a qualitatively different and often irreversible state. | larger: ⊕ complex system, ↺ feedback loop; siblings: △ emergence, ⇢ delay, ⊗ fragile | Scheffer et al. 2009 |

Sources are the works that define each concept; full references are in data/sources.bib.

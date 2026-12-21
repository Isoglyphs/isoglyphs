"""Generate specimen/index.html from the dictionary, the glyph modules and the
confusability report.

The page shows every glyph large and inline at 12 px in the GERD paragraph
from the chapter, each with its term, the system's Unicode fallback and its
rationale, plus a side-by-side grid for each confusable group.

Usage: uv run build/build_specimen.py   (after build/build_font.py)
"""

from __future__ import annotations

import ast
import csv
import html
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.confusability import GROUPS  # noqa: E402

DICTIONARY = ROOT / "data" / "dictionary.json"
GLYPHS = ROOT / "glyphs"
REPORT = ROOT / "reports" / "confusability.csv"
OUT = ROOT / "specimen" / "index.html"
FONT_NAME = "Isoglyphs-Regular"

# From "A Metalanguage" in Study of Progress (the annotated GERD paragraph),
# with glyphs updated to the current dictionary (⇠ → ⇢, see data/deprecated.json;
# ↷ → ⋔ for the missed signal, 2026-10-11, matching the chapter).
GERD = (
    "For projects such as GERD it was important to have information (ⓘ) sharing on the highest level "
    "between the main governments in the region. It gave opportunities to concerned partners to have "
    "control (⫯) on development. The three states sat in a relationship where each could only read the "
    "others' intentions from the outside (■), never from within. When that sharing worked, the arrangement "
    "held together and corrected its own small errors over time (⇌). Due to the situation in Sudan, the "
    "project started to be under risk (⊗), and delays (⇢) occurred. It was difficult for external observers "
    "to understand all the nuances involved (■), and the democratic system is influenced by (⇀) the "
    "economic current situation. A missed signal in one season no longer fixed itself; it accumulated into "
    "the next (⋔). What had looked like a stable agreement turned out to depend entirely on the flow of "
    "information between the parties (ⓘ)."
)


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def docstring(entry_id: str) -> str:
    tree = ast.parse((GLYPHS / f"{entry_id}.py").read_text(encoding="utf-8"))
    doc = ast.get_docstring(tree) or ""
    # Drop the leading "⊕ term:" label; the card already shows both.
    return " ".join(doc.split(":", 1)[-1].split())


def worst_pairs() -> dict[str, dict[str, tuple[float, str]]]:
    """font -> group -> (max IoU at 12 px, "a / b")."""
    out: dict[str, dict[str, tuple[float, str]]] = defaultdict(dict)
    if not REPORT.exists():
        return out
    with REPORT.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["size_px"] != "12" or r["same_group"] != "True":
                continue
            iou = float(r["iou"])
            g = r["group_a"]
            if iou > out[r["font"]].get(g, (-1, ""))[0]:
                out[r["font"]][g] = (iou, f"{r['glyph_a']} / {r['glyph_b']}")
    return out


def iso(glyph: str, term: str) -> str:
    return f'<span class="iso" role="img" aria-label="{esc(term)}">{esc(glyph)}</span>'


def gerd_html(entries: list[dict], wrap: bool) -> str:
    by_glyph = {e["glyph"]: e["term"] for e in entries}
    out = []
    for ch in GERD:
        if ch in by_glyph and wrap:
            out.append(iso(ch, by_glyph[ch]))
        else:
            out.append(esc(ch))
    return "".join(out)


def card(e: dict) -> str:
    rationale = e.get("rationale") or docstring(e["id"])
    status = e.get("rationale_status", "draft")
    return f"""
    <article class="card" id="{esc(e['id'])}">
      <div class="big">{iso(e['glyph'], e['term'])}</div>
      <div class="meta">
        <h3>{esc(e['term'])}</h3>
        <p class="code">{esc(e['codepoint'])} · {esc(e['unicode_name'].lower())}</p>
        <p class="fallback">Fallback <span class="fb">{esc(e['glyph'])}</span>
          <span class="inline">at 12 px: a {iso(e['glyph'], e['term'])} b</span></p>
        <p class="def">{esc(e['definition'])}</p>
        <p class="rationale"><span class="tag">{esc(status)}</span> {esc(rationale)}</p>
      </div>
    </article>"""


def group_grid(name: str, ids: list[str], entries: dict[str, dict], worst: dict) -> str:
    cells = []
    for gid in ids:
        e = entries[gid]
        cells.append(f"""
        <div class="cell">
          <div class="g48">{iso(e['glyph'], e['term'])}</div>
          <div class="g12">{iso(e['glyph'], e['term'])}</div>
          <div class="fb48">{esc(e['glyph'])}</div>
          <div class="fb12">{esc(e['glyph'])}</div>
          <div class="lbl">{esc(e['term'].split(' / ')[0])}</div>
        </div>""")
    stats = []
    for font, groups in sorted(worst.items()):
        if name in groups:
            iou, pair = groups[name]
            stats.append(f"<li><b>{esc(font)}</b>: {iou:.2f} ({esc(pair)})</li>")
    stats_html = f"<ul class='stats'>{''.join(stats)}</ul>" if stats else ""
    return f"""
    <section class="group">
      <h3>{esc(name.capitalize())}</h3>
      <div class="grid">{''.join(cells)}</div>
      <p class="note">Most similar pair at 12 px (IoU, 1 = identical):</p>
      {stats_html}
    </section>"""


CSS = """
@font-face {
  font-family: "Isoglyphs";
  src: url("../dist/Isoglyphs-Regular.woff2") format("woff2"),
       url("../dist/Isoglyphs-Regular.otf") format("opentype");
  unicode-range: UNICODE_RANGE;
}
:root {
  --paper: #fbfaf7; --ink: #1f1f1d; --muted: #6b6a65; --rule: #e4e3df;
  --accent: #256abf; --card: #ffffff;
  --text: "STIX Two Text", Georgia, serif;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --paper: #1a1a19; --ink: #ecebe7; --muted: #a3a29c; --rule: #383835;
    --accent: #6da7ec; --card: #222220;
  }
}
:root[data-theme="dark"] {
  --paper: #1a1a19; --ink: #ecebe7; --muted: #a3a29c; --rule: #383835;
  --accent: #6da7ec; --card: #222220;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--text); line-height: 1.5; }
main { max-width: 1120px; margin: 0 auto; padding: 32px 16px 80px; }
h1 { font-size: 2.2rem; font-weight: 500; margin: 0 0 4px; }
h2 { font-size: 1.3rem; font-weight: 600; margin: 48px 0 12px; border-bottom: 1px solid var(--rule); padding-bottom: 6px; }
h3 { font-size: 1.05rem; font-weight: 600; margin: 0; }
.sub { color: var(--muted); margin: 0 0 24px; }
.iso { font-family: "Isoglyphs", var(--text); }
.fb, .fb48, .fb12 { font-family: var(--text); }
.para { max-width: 68ch; }
.para p { margin: 0 0 6px; }
.para .at12 { font-size: 12px; }
.para .at16 { font-size: 16px; }
.label { color: var(--muted); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.06em; margin-top: 18px; }
.cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 12px; }
.card { display: flex; gap: 16px; background: var(--card); border: 1px solid var(--rule); border-radius: 8px; padding: 14px; }
.big { font-size: 72px; line-height: 1; width: 92px; flex: none; text-align: center; padding-top: 6px; }
.meta p { margin: 4px 0; font-size: 0.88rem; }
.code { color: var(--muted); font-size: 0.78rem !important; }
.fallback .fb { font-size: 1.4rem; vertical-align: -2px; }
.inline { color: var(--muted); margin-left: 10px; font-size: 12px; }
.inline .iso { color: var(--ink); }
.def { color: var(--ink); }
.rationale { color: var(--muted); font-style: italic; }
.tag { font-style: normal; font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.05em;
       border: 1px solid var(--rule); border-radius: 4px; padding: 0 5px; margin-right: 4px; }
.group { margin-bottom: 32px; }
.grid { display: grid; grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 6px; margin-top: 10px; }
.cell { background: var(--card); border: 1px solid var(--rule); border-radius: 8px; padding: 10px 4px; text-align: center; }
.g48, .fb48 { font-size: 48px; line-height: 1.15; }
.g12, .fb12 { font-size: 12px; line-height: 1.6; }
.fb48 { border-top: 1px dashed var(--rule); margin-top: 6px; padding-top: 4px; color: var(--muted); }
.fb12 { color: var(--muted); }
.lbl { font-size: 0.72rem; color: var(--muted); margin-top: 6px; line-height: 1.2; }
.note { color: var(--muted); font-size: 0.85rem; margin: 10px 0 2px; }
.stats { margin: 0; padding-left: 18px; font-size: 0.85rem; }
.legend-key { color: var(--muted); font-size: 0.85rem; }
@media (max-width: 720px) {
  .grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }
  .big { font-size: 56px; width: 70px; }
}
"""


def main() -> int:
    data = json.loads(DICTIONARY.read_text(encoding="utf-8"))
    entries = data["entries"]
    by_id = {e["id"]: e for e in entries}
    unicode_range = ", ".join(e["codepoint"] for e in entries)
    worst = worst_pairs()
    # Show the custom font first, then fallbacks.
    worst = dict(sorted(worst.items(), key=lambda kv: (not kv[0].startswith("Isoglyphs"), kv[0])))

    grouped = [by_id[i] for ids in GROUPS.values() for i in ids]
    rest = sorted((e for e in entries if e["id"] not in {e["id"] for e in grouped}), key=lambda e: e["term"])

    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Isoglyphs specimen</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=STIX+Two+Text:ital,wght@0,400;0,600;1,400&display=swap">
<style>{CSS.replace("UNICODE_RANGE", unicode_range)}</style>
</head>
<body>
<main>
  <h1>Isoglyphs</h1>
  <p class="sub">Glyph specimen · dictionary {esc(data['version'])} · built {date.today().isoformat()} ·
    set beside STIX Two Text. Draft for review: shapes and rationales are not final.</p>

  <h2>In running text</h2>
  <div class="para">
    <div class="label">Isoglyphs, 12 px</div>
    <p class="at12">{gerd_html(entries, wrap=True)}</p>
    <div class="label">Unicode fallback only, 12 px</div>
    <p class="at12">{gerd_html(entries, wrap=False)}</p>
    <div class="label">Isoglyphs, 16 px</div>
    <p class="at16">{gerd_html(entries, wrap=True)}</p>
  </div>

  <h2>Confusable groups</h2>
  <p class="legend-key">Each cell, top to bottom: Isoglyphs at 48 px and 12 px, then the system fallback at 48 px and 12 px.</p>
  {''.join(group_grid(g, ids, by_id, worst) for g, ids in GROUPS.items())}

  <h2>All glyphs</h2>
  <div class="cards">{''.join(card(e) for e in grouped + rest)}</div>
</main>
</body>
</html>
"""
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

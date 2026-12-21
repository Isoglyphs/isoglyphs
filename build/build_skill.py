"""Publish the glossing skill on the website.

The source is skills/isoglyphs-gloss/SKILL.md, which refers to files elsewhere
in the repository. The published copy bundles those files under the same
relative paths, so an agent can load it without the repository:

  docs/skill/isoglyphs-gloss.zip   the skill folder (SKILL.md, dictionary, font, guides)
  docs/skill/SKILL.md              single file with the dictionary appended
  docs/agent.html                  the skill itself, with download and install options

Usage: uv run build/build_skill.py
"""
from __future__ import annotations

import html
import io
import json
import re
import sys
import zipfile
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from build import preprint  # noqa: E402
DOCS = ROOT / "docs"
NAME = "isoglyphs-gloss"

BUNDLE = (
    "data/dictionary.json",
    "data/dictionary.md",
    "dist/Isoglyphs-Regular.otf",
    "dist/Isoglyphs-Regular.ttf",
    "dist/Isoglyphs-Regular.woff2",
    "integrations/isoglyphs.css",
    "integrations/isoglyphs.sty",
    "integrations/examples/example.html",
    "integrations/examples/example.md",
    "cheatsheet/isoglyphs_cheatsheet.pdf",
    "TEACHING.md",
    "OFL.txt",
    "LICENSE-DATA",
)

# (text in the source skill, text in the published copy). Each must occur once.
REWRITES = (
    ("in the Isoglyphs repository.\n---", "bundled with the skill.\n---"),
    ("`data/dictionary.json` in this repository.", "`data/dictionary.json` in this skill's folder\n(all paths here are relative to that folder)."),
    ("--font-path <repo>/dist", "--font-path <skill folder>/dist"),
    ("](../../TEACHING.md)", "](TEACHING.md)"),
)

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Isoglyphs agent skill</title>
<meta name="description" content="Load the Isoglyphs glossing skill into an AI agent: read it, copy it or download the skill folder.">
<style>
@font-face { font-family: "Isoglyphs"; src: url("fonts/Isoglyphs-Regular.woff2") format("woff2"); font-display: swap; unicode-range: __RANGE__; }
:root {
  --ink: #000; --muted: #555; --line: #ccc; --paper: #fff; --region: #f4f4f4; --accent: #0645ad;
  --sans: system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
  --glyph: "Isoglyphs", "STIX Two Math", "Cambria Math", "Apple Symbols", serif;
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--paper); color: var(--ink); font: 16px/1.5 "Isoglyphs", var(--sans); }
a { color: var(--accent); }
.g { font-family: var(--glyph); }
button { font: inherit; font-size: .9rem; color: inherit; background: #fff; border: 1px solid var(--line); padding: .1rem .5rem; cursor: pointer; }
button:hover { border-color: var(--ink); }
header { display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; align-items: baseline; padding: .8rem 1rem; border-bottom: 1px solid var(--line); }
header h1 { font-size: 1.25rem; margin: 0; }
header h1 .g { margin-right: .3rem; }
header p { margin: 0; color: var(--muted); }
header nav { margin-left: auto; display: flex; gap: 1rem; }
header nav a[aria-current] { color: var(--ink); text-decoration: none; font-weight: 600; }
main { display: grid; grid-template-columns: minmax(0, 1fr) 24rem; min-height: calc(100vh - 8rem); }
.doc { grid-column: 1; grid-row: 1; padding: 1rem; min-width: 0; }
.doc > * { max-width: 46rem; margin-left: auto; margin-right: auto; }
aside { grid-column: 2; grid-row: 1; border-left: 1px solid var(--line); padding: 1rem; align-self: start; position: sticky; top: 0; max-height: 100vh; overflow-y: auto; }
@media (max-width: 960px) {
  main { grid-template-columns: minmax(0, 1fr); }
  aside { grid-column: 1; grid-row: 1; position: static; max-height: none; border-left: 0; border-bottom: 1px solid var(--line); }
  .doc { grid-row: 2; }
}
aside h2 { font-size: .9rem; margin: 1.3rem 0 .4rem; }
aside h2:first-child { margin-top: 0; }
aside p, aside li { font-size: .9rem; margin: .35rem 0; }
aside ul { padding: 0; list-style: none; }
aside ul li { border-bottom: 1px solid var(--line); padding: .15rem 0; }
aside .primary { display: block; text-align: center; background: var(--ink); color: #fff; border: 1px solid var(--ink); padding: .35rem; text-decoration: none; }
pre { background: var(--region); padding: .6rem .8rem; overflow-x: auto; font-size: .8rem; }
aside pre { white-space: pre-wrap; word-break: break-all; margin: .4rem 0; }
code { font: .85em ui-monospace, Menlo, "Isoglyphs", monospace; background: var(--region); padding: 0 .2rem; }
pre code { padding: 0; font-size: 1em; }
.file { display: flex; justify-content: space-between; gap: 1rem; border: 1px solid var(--line); background: var(--region); padding: .4rem .8rem; font-size: .9rem; }
.card { border: 1px solid var(--line); border-top: 0; padding: .6rem .8rem; font-size: .9rem; color: var(--muted); }
.doc h1 { font-size: 1.4rem; margin-top: 1.2rem; }
.doc h2 { font-size: 1.1rem; margin-top: 1.8rem; border-bottom: 1px solid var(--line); }
table { border-collapse: collapse; width: 100%; font-size: .95rem; }
th, td { text-align: left; vertical-align: top; padding: .35rem .5rem; border-bottom: 1px solid var(--line); }
th { font-size: .85rem; color: var(--muted); }
footer { padding: 1rem; color: var(--muted); font-size: .85rem; border-top: 1px solid var(--line); }
</style>
</head>
<body>
<header>
  <h1><span class="g" aria-hidden="true">⊕</span>Isoglyphs agent skill</h1>
  <p>Have an AI agent gloss a text, then check its readings.</p>
  <nav aria-label="Pages"><a href="index.html">Explorer</a><a href="editor.html">Editor</a><a href="learn.html">Learn</a><a href="agent.html" aria-current="page">Agent skill</a></nav>
</header>
<main>
  <aside>
    __CITE__
    <p>The preprint proposes an AI-assisted glossing tool; this skill is one.</p>
    <h2>Install the skill folder</h2>
    <a class="primary" href="skill/isoglyphs-gloss.zip" download>Download isoglyphs-gloss.zip</a>
    <p>For Claude Code, run this in a terminal:</p>
    <pre id="cmd"></pre>
    <button id="copycmd">Copy command</button>
    <p>In the Claude apps, upload the zip as a skill. For another agent that reads <code>SKILL.md</code> folders, unzip it into that agent's skills folder.</p>
    <h2>Or load one file</h2>
    <p>The text of this page with the dictionary appended, for a chat or a system prompt. No font files.</p>
    <button id="copyskill">Copy SKILL.md</button> <a href="skill/SKILL.md" download>Download</a>
    <p id="status" role="status"></p>
    <h2>Try asking</h2>
    <ul>
      <li>“Gloss this passage with isoglyphs.”</li>
      <li>“Check my gloss against the pairing rule.”</li>
      <li>“Set up the Isoglyphs font in Obsidian.”</li>
    </ul>
    <h2>In the zip</h2>
    <ul>__FILES__</ul>
  </aside>
  <article class="doc">
    <div class="file"><strong>SKILL.md</strong><span>isoglyphs-gloss</span></div>
    <div class="card">__DESCRIPTION__</div>
    __SKILL__
  </article>
</main>
<footer>The skill uses the Isoglyphs dictionary (CC BY 4.0) and companion font (SIL Open Font License). A gloss is one observer's reading; check it before you use it.</footer>
<script id="raw" type="application/json">__RAW__</script>
<script>
"use strict";
const raw = JSON.parse(document.getElementById("raw").textContent);
const zip = new URL("skill/isoglyphs-gloss.zip", location.href).href;
const cmd = document.getElementById("cmd");
cmd.textContent = `mkdir -p ~/.claude/skills && f=$(mktemp) && curl -fsSL "${zip}" -o "$f" && unzip -o "$f" -d ~/.claude/skills && rm "$f"`;
const copy = async text => {
  let msg = "Copied.";
  try { await navigator.clipboard.writeText(text); }
  catch (_) { msg = "Could not copy. Select the text or download the file instead."; }
  document.getElementById("status").textContent = msg;
};
document.getElementById("copycmd").onclick = () => copy(cmd.textContent);
document.getElementById("copyskill").onclick = () => copy(raw);
</script>
</body>
</html>
"""


def render_page(skill: str, single: str) -> str:
    """The web page: the skill itself, rendered, beside the install options."""
    _, front, body = skill.split("---\n", 2)
    description = front.split("description: ", 1)[1].strip()
    # Links to bundled files would 404 on the site; keep their text only.
    body = re.sub(r"\[([^\]]+)\]\((?!https?:|#)[^)]+\)", r"\1", body)
    rendered = MarkdownIt("commonmark").enable("table").render(body)
    entries = json.loads((ROOT / "data" / "dictionary.json").read_text(encoding="utf-8"))["entries"]
    values = {
        "__RANGE__": ", ".join(e["codepoint"] for e in entries),
        "__CITE__": preprint.BOX,
        "__FILES__": "".join(f"<li><code>{html.escape(p)}</code></li>" for p in ("SKILL.md", *BUNDLE)),
        "__DESCRIPTION__": html.escape(description),
        "__SKILL__": rendered,
        "__RAW__": json.dumps(single, ensure_ascii=False).replace("</", "<\\/"),
    }
    return preprint.inject(re.sub("|".join(values), lambda m: values[m[0]], PAGE))


def published_skill() -> str:
    text = (ROOT / "skills" / NAME / "SKILL.md").read_text(encoding="utf-8")
    for old, new in REWRITES:
        if text.count(old) != 1:
            raise SystemExit(f"SKILL.md: expected exactly one {old!r}")
        text = text.replace(old, new)
    return text


def bundle(skill: str) -> bytes:
    files = {"SKILL.md": skill.encode("utf-8")}
    files |= {path: (ROOT / path).read_bytes() for path in BUNDLE}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for path, data in files.items():
            # Fixed timestamp, so rebuilding unchanged files gives the same zip.
            info = zipfile.ZipInfo(f"{NAME}/{path}", date_time=(1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    return buf.getvalue()


def main() -> int:
    skill = published_skill()
    table = (ROOT / "data" / "dictionary.md").read_text(encoding="utf-8").removeprefix("# Isoglyphs dictionary\n").lstrip()
    out = DOCS / "skill"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{NAME}.zip").write_bytes(bundle(skill))
    single = (
        f"{skill}\n## Appendix: the dictionary\n\n"
        "If `data/dictionary.json` is not available, use this table.\n\n" + table)
    (out / "SKILL.md").write_text(single, encoding="utf-8")
    (DOCS / "agent.html").write_text(render_page(skill, single), encoding="utf-8")
    print("Wrote docs/agent.html and docs/skill/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

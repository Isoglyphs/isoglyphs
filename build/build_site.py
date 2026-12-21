"""Build the interactive Isoglyphs explorer for GitHub Pages.

Writes docs/ (publish it with Settings > Pages > "Deploy from a branch", folder /docs):

  docs/index.html                     single page, no external dependencies
                                      (links to docs/editor.html, built by build/build_editor.py)
  docs/fonts/Isoglyphs-Regular.woff2  copied from dist/

Data comes from data/dictionary.json (entries, relations, sources) and
data/sources.bib (full references for the sources). Everything is embedded in
the page, so it also works when opened straight from disk.

Usage: uv run build/build_site.py
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from build import preprint  # noqa: E402
from build.tour import inject as inject_tour  # noqa: E402
DOCS = ROOT / "docs"

# Layout of the map: Figure 1 of the paper (dictionary map network). Families sit under headings around the
# root ⊕ complex system, with no relation lines; relations show on selection.
# (family, heading, centre x, first row y, columns, member ids left to right,
# top to bottom). Units are the figure's centimetres; y points up.
LAYOUT = (
    ("organisational forms", "Organisational forms", -6.5, 6.2, 2, ("centralized-control", "network")),
    ("atomic relations", "Atomic relations", 0.0, 6.2, 2, ("causal", "delay")),
    ("epistemic stances", "Knowledge of internal workings", 6.5, 6.2, 2, ("white-box-system", "black-box-system")),
    ("structures and dynamics", "Structures and dynamics", -6.5, 2.6, 3, (
        "self-organization", "feedback-loop", "attenuation",
        "learning", "tipping-point", "amplification",
        "path-dependence", "emergence", "homeostasis")),
    ("architectural elements", "Architectural elements", 6.5, 2.6, 3, (
        "variety", "constraint", "information",
        "requisite-variety", "signal", "noise",
        "goal", "control-lever", "stock")),
    ("response stances", "Response stances", -6.5, -4.7, 4, ("antifragile", "fragile", "resilience", "robust")),
    ("structural part", "Structural part", 0.0, -4.7, 1, ("subsystem",)),
    ("distinctions", "Distinctions", 6.5, -4.7, 2, ("observer", "boundary")),
)
# Short labels used in the paper's figure where they differ from the term.
MAP_LABEL = {
    "white-box-system": "white box", "black-box-system": "black box",
    "path-dependence": "path dependence", "self-organization": "self-organisation",
}


def positions() -> dict[str, tuple[float, float]]:
    pos = {"complex-system": (0.0, 0.0)}
    for _, _, cx, y, cols, ids in LAYOUT:
        step = 2.2 if cols == 4 else 2.85
        for i, eid in enumerate(ids):
            pos[eid] = (round(cx + (i % cols - (cols - 1) / 2) * step, 3), round(y - (i // cols) * 1.9, 3))
    return pos


GUIDED_PATH = (
    ("complex-system", "Start with the whole system and look for structures within it."),
    ("feedback-loop", "Look for a chain of effects that returns to influence its starting point."),
    ("causal", "Follow one cause-and-effect link within the loop."),
    ("delay", "Ask how much time passes between the cause and its effect."),
)


def parse_bib(text: str) -> dict[str, dict[str, str]]:
    """Minimal BibTeX reader for the hand-written entries in data/sources.bib."""
    out: dict[str, dict[str, str]] = {}
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", text, re.S):
        kind, key, body = m.groups()
        fields = {"type": kind.lower()}
        for f in re.finditer(r"(\w+)\s*=\s*\{(.*?)\}\s*,?\s*$", body, re.M):
            fields[f.group(1).lower()] = f.group(2)
        out[key.strip()] = fields
    return out


def detex(s: str) -> str:
    s = s.replace('{\\"a}', "ä").replace('{\\"o}', "ö").replace('{\\"u}', "ü")
    s = s.replace("\\&", "&").replace("--", "–")
    return re.sub(r"[{}]", "", s)


def authors(a: str) -> str:
    names = [detex(n.strip()) for n in a.split(" and ")]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def reference(f: dict[str, str]) -> str:
    """Harvard-style reference as plain text, for display."""
    a, y, t = authors(f.get("author", "")), f.get("year", "n.d."), detex(f.get("title", ""))
    if f["type"] == "article":
        tail = detex(f.get("journal", ""))
        if f.get("volume"):
            tail += f", Vol. {f['volume']}"
        if f.get("number"):
            tail += f" No. {f['number']}"
        if f.get("pages"):
            tail += f", pp. {detex(f['pages'])}"
        return f'{a} ({y}), "{t}", {tail}.'
    if f["type"] in ("incollection", "inbook"):
        pub = ", ".join(x for x in (detex(f.get("publisher", "")), detex(f.get("address", ""))) if x)
        pages = f", pp. {detex(f['pages'])}" if f.get("pages") else ""
        return f'{a} ({y}), "{t}", in {detex(f.get("booktitle", ""))}, {pub}{pages}.'
    pub = ", ".join(x for x in (detex(f.get("publisher", "")), detex(f.get("address", ""))) if x)
    return f"{a} ({y}), {t}, {pub}." if pub else f"{a} ({y}), {t}."


def link(f: dict[str, str]) -> str | None:
    if f.get("doi"):
        return "https://doi.org/" + f["doi"]
    return f.get("url")


def payload() -> dict:
    data = json.loads((ROOT / "data" / "dictionary.json").read_text(encoding="utf-8"))
    bib = parse_bib((ROOT / "data" / "sources.bib").read_text(encoding="utf-8"))
    sources: dict[str, dict] = {}
    entries = []
    entry_ids = {e["id"] for e in data["entries"]}
    POS = positions()
    if missing := entry_ids - POS.keys():
        raise SystemExit(f"Missing explorer coordinates: {', '.join(sorted(missing))}")
    for e in data["entries"]:
        for s in e.get("sources", []):
            key = s["bibkey"]
            if key not in bib:
                raise SystemExit(f"{e['id']}: unknown source citation key {key!r} in data/sources.bib")
            f = bib[key]
            sources.setdefault(s["bibkey"], {
                "key": s["bibkey"], "label": s["label"], "year": int(f.get("year", "0")[:4] or 0),
                "reference": reference(f), "link": link(f), "entries": [],
            })["entries"].append(e["id"])
        x, y = POS[e["id"]]
        entries.append({
            "id": e["id"], "glyph": e["glyph"], "codepoint": e["codepoint"], "term": e["term"],
            "definition": e["definition"], "rationale": e.get("rationale", ""), "family": e["family"],
            "larger": e["connected_to"]["larger"], "siblings": e["connected_to"]["siblings"],
            "smaller": e["connected_to"]["smaller"],
            "sources": [s["bibkey"] for s in e.get("sources", [])], "x": x, "y": y,
            "label": MAP_LABEL.get(e["id"], e["term"]),
        })
    by_id = {e["id"]: e for e in entries}
    for (parent, _), (child, _) in zip(GUIDED_PATH, GUIDED_PATH[1:]):
        if parent not in by_id or child not in by_id or (
            child not in by_id[parent]["smaller"] and parent not in by_id[child]["larger"]
        ):
            raise SystemExit(f"Missing guided path relation: {parent} → {child}")
    return {
        "version": data["version"], "license": data["license"], "entries": entries,
        "sources": sorted(sources.values(), key=lambda s: (s["year"], s["label"])),
        "families": [{"family": f, "title": t, "x": cx, "y": y + 0.9} for f, t, cx, y, _, _ in LAYOUT],
        "guided_path": GUIDED_PATH,
    }

TOUR = [
    {"title": "The Isoglyphs explorer", "text": "Isoglyphs are 32 glyphs for the structures that recur across complex systems. This page shows what each one means and how they connect."},
    {"sel": "#view", "title": "The map", "text": "The 32 glyphs, grouped by family around the root, ⊕ complex system. Click a glyph to select it; its related entries stay highlighted."},
    {"sel": "#panel", "title": "Details", "text": "The selected glyph's definition, why it has this shape, how to write it on first use, its related entries and the work that defines it."},
    {"sel": "nav.tabs", "title": "Other views", "text": "Switch to the full dictionary as a table, or to a timeline of the sources."},
    {"sel": ".toolbar", "title": "Search and filter", "text": "Search terms, definitions and authors, or hide families you don't need."},
    {"sel": ".guided", "title": "A guided path", "text": "New here? Follow one feedback loop through the dictionary, step by step."},
    {"sel": "a.pagelink", "title": "Write and practise", "text": "Write prose with isoglyphs in the editor, or learn them in Learn. The agent skill lets an AI model gloss for you. Replay this tour with the Tour button."},
]


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Isoglyphs explorer</title>
<meta name="description" content="Explore the Isoglyphs dictionary: 32 glyphs for cybernetic and complex-systems structures, how they connect, and the works that define them.">
<style>
@font-face { font-family: "Isoglyphs"; src: url("fonts/Isoglyphs-Regular.woff2") format("woff2"); font-display: swap; }
:root {
  --ink: #000; --muted: #555; --line: #ccc; --paper: #fff; --region: #f4f4f4; --accent: #0645ad; --panel: #fff;
  --sans: system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
  --glyph: "Isoglyphs", "STIX Two Math", "Cambria Math", "Apple Symbols", serif;
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--paper); color: var(--ink); font: 16px/1.5 var(--sans); }
a { color: var(--accent); }
.g { font-family: var(--glyph); }
button { font: inherit; font-size: .9rem; color: inherit; background: #fff; border: 1px solid var(--line); padding: .1rem .5rem; cursor: pointer; }
button:hover { border-color: var(--ink); }
header { display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; align-items: baseline; padding: .8rem 1rem; border-bottom: 1px solid var(--line); }
header h1 { font-size: 1.25rem; margin: 0; }
header h1 .g { margin-right: .3rem; }
header p { margin: 0; color: var(--muted); }
footer { padding: 1rem; color: var(--muted); font-size: .85rem; border-top: 1px solid var(--line); }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }
nav.tabs { display: flex; gap: .25rem; margin-left: auto; }
nav.tabs button[aria-selected="true"] { background: var(--ink); color: #fff; border-color: var(--ink); }
.toolbar { display: flex; flex-wrap: wrap; gap: .5rem 1rem; align-items: center; padding: .6rem 1rem; }
.toolbar input[type=search] { font: inherit; padding: .2rem .4rem; border: 1px solid var(--line); min-width: 16rem; max-width: 100%; }
.toolbar label { color: var(--muted); font-size: .9rem; cursor: pointer; }
.families { display: flex; flex-wrap: wrap; gap: .3rem; }
.families button { font-size: .8rem; }
.families button.off { opacity: .35; }
main { display: grid; grid-template-columns: minmax(0, 1fr) 24rem; min-height: calc(100vh - 8rem); }
@media (max-width: 960px) { main { grid-template-columns: 1fr; } }
#view { position: relative; padding: .5rem 1rem 1rem; }
svg { width: 100%; height: auto; display: block; }
.heading { font-size: .36px; font-weight: 600; text-anchor: middle; }
.node { cursor: pointer; }
.node .hit { fill: transparent; stroke: none; }
.node.root .hit { fill: #f6f6f6; stroke: #333; stroke-width: .035; }
.node .glyph { font-family: var(--glyph); font-size: .7px; text-anchor: middle; dominant-baseline: central; }
.node .term { font-size: .28px; text-anchor: middle; }
.node .src { font-size: .23px; text-anchor: middle; fill: var(--muted); }
.node .rootlbl { font-size: .25px; font-weight: 600; text-anchor: middle; }
.node .note { font-size: .24px; text-anchor: middle; }
.node:hover .hit, .node:focus .hit { fill: #f4f4f4; }
.node:focus { outline: none; }
.node:focus-visible .hit { stroke: var(--accent); stroke-width: .04; }
.node.selected .hit { fill: #eef3fb; stroke: var(--accent); stroke-width: .05; }
.dim { opacity: .14; }
.hide-src .src { display: none; }
aside { border-left: 1px solid var(--line); padding: 1rem; overflow-y: auto; max-height: calc(100vh - 8rem); position: sticky; top: 0; }
@media (max-width: 960px) { aside { border-left: 0; border-top: 1px solid var(--line); max-height: none; position: static; } }
aside .big { font-family: var(--glyph); font-size: 4rem; line-height: 1; }
aside h2 { margin: .3rem 0 0; font-size: 1.4rem; }
aside .meta { color: var(--muted); font-size: .9rem; }
aside h3 { font-size: .9rem; margin: 1.1rem 0 .3rem; }
aside .chips { display: flex; flex-wrap: wrap; gap: .3rem; }
button.chip .g { margin-right: .25rem; }
aside .ref { font-size: .9rem; margin: .3rem 0; }
aside .example { border-left: 3px solid var(--line); padding: .3rem .6rem; }
aside button.copy { margin-left: .5rem; }
a.lnk { font-size: .85em; white-space: nowrap; }
a.pagelink { white-space: nowrap; }
.intro p { margin: .4rem 0; }
.promo { border: 1px solid var(--ink); padding: .5rem .7rem; margin-bottom: 1rem; font-size: .9rem; }
.promo p { margin: .2rem 0; }
table { border-collapse: collapse; width: 100%; font-size: .95rem; }
th, td { text-align: left; vertical-align: top; padding: .4rem .5rem; border-bottom: 1px solid var(--line); }
th { font-size: .85rem; color: var(--muted); }
td.gl { font-family: var(--glyph); font-size: 1.5rem; width: 3rem; text-align: center; }
tr.row { cursor: pointer; } tr.row:hover { background: var(--region); }
.timeline { list-style: none; padding: 0; margin: 0; }
.timeline li { display: grid; grid-template-columns: 4rem 1fr; gap: 1rem; padding: .6rem 0; border-bottom: 1px solid var(--line); }
.timeline .yr { color: var(--muted); }
.timeline .gls { margin-top: .3rem; display: flex; flex-wrap: wrap; gap: .3rem; }
.guided { padding: .6rem 1rem; border-bottom: 1px solid var(--line); }
.guided summary { cursor: pointer; }
.guided ol { max-width: 46rem; }
.guided li + li { margin-top: .6rem; }
.guided p { margin: .25rem 0; }
/* Desktop: the whole explorer fits the window; the map scales down, the panel and lists scroll. */
@media (min-width: 961px) {
  html, body { height: 100%; }
  body { display: flex; flex-direction: column; overflow: hidden; }
  header, .guided, .toolbar, footer { flex: none; }
  .guided[open] { max-height: 40vh; overflow-y: auto; }
  header { flex-wrap: nowrap; padding: .5rem 1rem; }
  header h1, header a.pagelink { flex: none; white-space: nowrap; }
  header p { flex: 1 1 auto; min-width: 0; font-size: .85rem; }
  nav.tabs { flex: none; }
  .toolbar { padding: .4rem 1rem; }
  .guided { padding: .35rem 1rem; }
  main { flex: 1; min-height: 0; grid-template-rows: minmax(0, 1fr); }
  #view { min-height: 0; overflow-y: auto; padding: .25rem 1rem; }
  #view > div > svg { position: absolute; top: .25rem; left: 1rem; width: calc(100% - 2rem); height: calc(100% - .5rem); }
  aside { max-height: none; height: 100%; position: static; }
  footer { padding: .35rem 1rem; font-size: .75rem; }
}
</style>
</head>
<body>
<header>
  <h1><span class="g" aria-hidden="true">⊕</span>Isoglyphs explorer</h1>
  <p>32 glyphs for the structures that recur across complex systems, how they connect, and where each idea comes from.</p>
  <nav class="tabs" role="tablist" aria-label="Views">
    <button role="tab" aria-selected="true" data-view="map">Map</button>
    <button role="tab" aria-selected="false" data-view="list">Dictionary</button>
    <button role="tab" aria-selected="false" data-view="sources">Sources</button>
  </nav>
  <a class="pagelink" href="editor.html">Editor</a>
  <a class="pagelink" href="learn.html">Learn</a>
  <a class="pagelink" href="agent.html">Agent skill</a>
  <button class="tourbtn" id="tourbtn">Tour</button>
</header>
<details class="guided">
  <summary>Follow a feedback loop through the dictionary</summary>
  <ol id="guided-path"></ol>
</details>
<div class="toolbar">
  <input type="search" id="q" placeholder="Search terms, definitions, authors…" aria-label="Search the dictionary">
  <label><input type="checkbox" id="showsrc" checked> show sources on the map</label>
  <div class="families" id="families" aria-label="Filter by family"></div>
</div>
<main>
  <section id="view" aria-live="polite"></section>
  <aside id="panel"></aside>
</main>
<footer>
  Isoglyphs dictionary version <span id="ver"></span>, <span id="lic"></span>. Glyphs are standard Unicode characters, shown here in the Isoglyphs companion font (SIL Open Font License).
  Every entry is part of ⊕ complex system; select one to highlight the entries it connects to.
  Sources name the work that defines each concept; links go to the publisher's record where one exists.
</footer>
<template id="preprint">__CITE__</template>
<script id="data" type="application/json">__DATA__</script>
<script>
"use strict";
const D = JSON.parse(document.getElementById("data").textContent);
const E = Object.fromEntries(D.entries.map(e => [e.id, e]));
const S = Object.fromEntries(D.sources.map(s => [s.key, s]));
const FAMS = D.families.map(r => r.family);
const state = { view: "map", sel: null, q: "", off: new Set() };
document.getElementById("ver").textContent = D.version;
document.getElementById("lic").textContent = D.license.replace("CC-BY-4.0", "CC BY 4.0");

const el = (tag, attrs = {}, ...kids) => {
  const svgTags = ["svg","g","rect","circle","text","path","line","defs","marker","title"];
  const n = svgTags.includes(tag) ? document.createElementNS("http://www.w3.org/2000/svg", tag) : document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) n.setAttribute(k, v);
  }
  for (const k of kids.flat(Infinity)) if (k !== null && k !== undefined && k !== false) n.append(k.nodeType ? k : String(k));
  return n;
};
const esc = s => s;

for (const [id, explanation] of D.guided_path) {
  const entry = E[id];
  document.getElementById("guided-path").append(el("li", {},
    el("strong", {}, entry.term, " ", el("span", { class: "g", "aria-hidden": "true" }, entry.glyph)),
    el("p", {}, explanation),
    el("p", {}, entry.definition),
    entry.sources.map(key => {
      const source = S[key];
      return el("p", { class: "ref" },
        source.link ? el("a", { href: source.link }, source.reference) : source.reference);
    })));
}

function matches(e) {
  if (state.off.has(e.family)) return false;
  if (!state.q) return true;
  const q = state.q.toLowerCase();
  const src = e.sources.map(k => S[k].reference).join(" ");
  return [e.term, e.definition, e.rationale, e.glyph, e.family, src].join(" ").toLowerCase().includes(q);
}
function neighbours(id) {
  const e = E[id], out = new Set([id, ...e.larger, ...e.smaller, ...e.siblings]);
  for (const o of D.entries) if (o.larger.includes(id) || o.smaller.includes(id) || o.siblings.includes(id)) out.add(o.id);
  return out;
}

// ---------- map ----------
function drawMap() {
  const svg = el("svg", { viewBox: "-11.3 -7.6 22.6 13.9", role: "img", "aria-label": "Map of the Isoglyphs dictionary, grouped by family around complex system" });
  const nb = state.sel ? neighbours(state.sel) : null;
  for (const f of D.families)
    svg.append(el("text", { class: "heading" + (state.off.has(f.family) ? " dim" : ""), x: f.x, y: -f.y }, f.title));
  // The root, drawn as the paper's centre box.
  const root = E["complex-system"];
  for (const e of D.entries) {
    const centre = e.id === root.id, [x, y] = [e.x, -e.y];
    const src = e.sources.map(k => S[k].label).join("; ");
    const g = el("g", {
      class: "node" + (centre ? " root" : "") + (state.sel === e.id ? " selected" : "") + ((nb && !nb.has(e.id)) || !matches(e) ? " dim" : ""),
      tabindex: 0, role: "button", "aria-label": `${e.term}, ${e.glyph}`,
      onclick: () => select(e.id), onkeydown: ev => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); select(e.id); } },
    }, el("title", {}, `${e.glyph} ${e.term}`));
    if (centre) {
      g.append(el("rect", { class: "hit", x: -2.15, y: -1.65, width: 4.3, height: 3.3 }),
        el("text", { class: "rootlbl", x: 0, y: -1.05 }, "DICTIONARY ROOT"),
        el("text", { class: "glyph", x: 0, y: -.35, style: "font-size:1.05px" }, e.glyph),
        el("text", { class: "term", x: 0, y: .42, style: "font-size:.42px;font-weight:600" }, e.label),
        el("text", { class: "note", x: 0, y: .95 }, "All other entries link to this root"),
        el("text", { class: "src", x: 0, y: 1.35 }, src));
    } else {
      const lines = [e.label];
      const lh = .36, h = 1.05 + lines.length * lh + (src ? .3 : 0);
      g.append(el("rect", { class: "hit", x: x - 1.2, y: y - .5, width: 2.4, height: h, rx: .12 }),
        el("text", { class: "glyph", x, y }, e.glyph));
      lines.forEach((t, i) => g.append(el("text", { class: "term", x, y: y + .75 + i * lh }, t)));
      if (src) g.append(el("text", { class: "src", x, y: y + .75 + lines.length * lh }, src));
    }
    svg.append(g);
  }
  return el("div", { class: document.getElementById("showsrc").checked ? "" : "hide-src" }, svg);
}

// ---------- dictionary table ----------
function drawList() {
  const rows = D.entries.filter(matches).sort((a, b) => FAMS.indexOf(a.family) - FAMS.indexOf(b.family) || a.term.localeCompare(b.term));
  return el("table", {}, el("thead", {}, el("tr", {}, ["", "Term", "Definition", "Source"].map(h => el("th", {}, h)))),
    el("tbody", {}, rows.map(e => el("tr", { class: "row", onclick: () => select(e.id) },
      el("td", { class: "gl" }, e.glyph),
      el("td", {}, el("strong", {}, e.term), el("div", { class: "meta", style: "color:var(--muted);font-size:.85rem" }, e.family)),
      el("td", {}, e.definition),
      el("td", {}, e.sources.map(k => S[k].label).join("; "))))));
}

// ---------- sources timeline ----------
function drawSources() {
  const q = state.q.toLowerCase();
  const list = D.sources.filter(s => s.entries.some(id => matches(E[id])) || (q && s.reference.toLowerCase().includes(q)));
  return el("div", {},
    el("p", { class: "intro", style: "color:var(--muted);max-width:46rem" }, "The works that define the dictionary's concepts, in order of publication. Together they trace a century of thinking about systems, from physiology and engineering to ecology and economics. Select a glyph to open its entry."),
    el("ol", { class: "timeline" }, list.map(s => el("li", {},
      el("div", { class: "yr" }, s.year),
      el("div", {},
        el("div", {}, s.reference, s.link ? [" ", el("a", { href: s.link, target: "_blank", rel: "noopener", class: "lnk" }, s.link.includes("doi.org") ? "DOI ↗" : "link ↗")] : null),
        el("div", { class: "gls" }, s.entries.map(id => chip(id))))))));
}

// ---------- panel ----------
function chip(id) {
  const e = E[id]; if (!e) return null;
  return el("button", { class: "chip", onclick: () => select(id) }, el("span", { class: "g" }, e.glyph), e.term);
}
function drawPanel() {
  const p = document.getElementById("panel"); p.replaceChildren();
  if (!state.sel) {
    p.append(el("div", { class: "intro" },
      document.getElementById("preprint").content.cloneNode(true),
      el("div", { class: "promo" },
        el("strong", {}, "Gloss with an AI agent"),
        el("p", {}, "Load the glossing skill into your agent and have it mark up a text for you to check."),
        el("a", { href: "agent.html" }, "Get the agent skill →")),
      el("h2", {}, "How to read the map"),
      el("p", {}, "Each glyph is an isoglyph: one Unicode character for one structure that recurs across domains, such as ↺ feedback loop or ⇢ delay. The headings group them into families, around the dictionary root ⊕ complex system."),
      el("p", {}, "Select a glyph to see its definition, the work that defines it and the entries it connects to; those stay highlighted on the map. A ⇀ causal relation, for example, is part of a ↺ feedback loop and can be qualified by a ⇢ delay."),
      el("p", {}, "The grey line under each term names the work associated with the concept."),
      el("h3", {}, "The pairing rule"),
      el("p", { class: "example" }, "The first time a glyph appears in a text it stands next to its term, as in “body temperature stays within bounds through balancing feedback (homeostasis ", el("span", { class: "g" }, "⇌"), ")”. After that the glyph can appear alone.")));
    return;
  }
  const e = E[state.sel];
  const copy = el("button", { class: "copy", onclick: async ev => { try { await navigator.clipboard.writeText(e.glyph); ev.target.textContent = "copied"; setTimeout(() => ev.target.textContent = "copy glyph", 1200); } catch (_) {} } }, "copy glyph");
  const rel = (label, ids) => ids.filter(i => E[i]).length ? [el("h3", {}, label), el("div", { class: "chips" }, ids.map(chip))] : [];
  const smallerOf = D.entries.filter(o => o.larger.includes(e.id)).map(o => o.id);
  const smaller = [...new Set([...e.smaller, ...smallerOf])];
  p.append(...[
    el("div", { class: "big", "aria-hidden": "true" }, e.glyph),
    el("h2", {}, e.term, copy),
    el("div", { class: "meta" }, `${e.codepoint} · ${e.family}`),
    el("h3", {}, "Definition"), el("p", {}, e.definition),
    e.rationale ? [el("h3", {}, "Why this shape"), el("p", {}, e.rationale)] : null,
    el("h3", {}, "First use in a text"),
    el("p", { class: "example" }, `… (${e.term.split(" / ")[0]} `, el("span", { class: "g" }, e.glyph), ") …"),
    ...rel("Part of", e.larger), ...rel("Siblings", e.siblings), ...rel("Contains", smaller),
    e.sources.length ? [el("h3", {}, e.sources.length > 1 ? "Sources" : "Source"),
      e.sources.map(k => el("p", { class: "ref" }, S[k].reference, S[k].link ? [" ", el("a", { href: S[k].link, target: "_blank", rel: "noopener", class: "lnk" }, S[k].link.includes("doi.org") ? "DOI ↗" : "link ↗")] : null))] : null,
    el("p", { style: "margin-top:1.2rem" }, el("button", { class: "chip", onclick: () => select(null) }, "← back to overview")),
  ].flat(Infinity).filter(Boolean));
}

// ---------- wiring ----------
function render() {
  const v = document.getElementById("view");
  v.replaceChildren(state.view === "map" ? drawMap() : state.view === "list" ? drawList() : drawSources());
  drawPanel();
  for (const b of document.querySelectorAll("nav.tabs button")) b.setAttribute("aria-selected", b.dataset.view === state.view);
  for (const b of document.querySelectorAll("#families button")) b.classList.toggle("off", state.off.has(b.dataset.f));
}
function select(id) {
  state.sel = id && state.sel === id && state.view === "map" ? null : id;
  history.replaceState(null, "", state.sel ? "#" + state.sel : location.pathname);
  render();
  if (state.sel && window.innerWidth < 960) document.getElementById("panel").scrollIntoView({ behavior: "smooth" });
}
for (const f of FAMS) document.getElementById("families").append(el("button", { "data-f": f, onclick: () => { state.off.has(f) ? state.off.delete(f) : state.off.add(f); render(); } }, f));
for (const b of document.querySelectorAll("nav.tabs button")) b.addEventListener("click", () => { state.view = b.dataset.view; render(); });
document.getElementById("q").addEventListener("input", ev => { state.q = ev.target.value.trim(); render(); });
document.getElementById("showsrc").addEventListener("change", render);
document.addEventListener("keydown", ev => { if (ev.key === "Escape") select(null); });
const h = decodeURIComponent(location.hash.slice(1));
if (E[h]) state.sel = h; else if (h === "list" || h === "sources") state.view = h;
for (const b of document.querySelectorAll("nav.tabs button")) b.addEventListener("click", () => history.replaceState(null, "", b.dataset.view === "map" ? location.pathname : "#" + b.dataset.view));
render();
</script>
</body>
</html>
"""


def main() -> int:
    data = json.dumps(payload(), ensure_ascii=False).replace("</", "<\\/")
    DOCS.mkdir(exist_ok=True)
    (DOCS / "fonts").mkdir(exist_ok=True)
    shutil.copy(ROOT / "dist" / "Isoglyphs-Regular.woff2", DOCS / "fonts" / "Isoglyphs-Regular.woff2")
    page = inject_tour(preprint.inject(PAGE.replace("__DATA__", data).replace("__CITE__", preprint.BOX)), "isoglyphs-tour-explorer", TOUR)
    (DOCS / "index.html").write_text(page, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("")
    print(f"Wrote {DOCS.relative_to(ROOT)}/index.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

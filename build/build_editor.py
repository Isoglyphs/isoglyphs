"""Build the Isoglyphs editor for GitHub Pages.

Writes docs/editor.html: a single page, no external dependencies, where people
write prose and insert isoglyphs inline. Glyphs are inserted as their standard
Unicode characters, so the text stays plain and copy-pasteable anywhere.

  - type ":" and part of a term (":feed") to pick a glyph from a menu
  - or click a glyph in the palette; Shift pairs it with its term, "(fragile ⊗)"
  - the side panel lists the glyphs used, flags a first use without its term
    (the pairing rule) and offers to gloss dictionary terms found in the text
  - export as plain text / Markdown, or as HTML with the accessibility markup
    from ACCESSIBILITY.md

The draft is kept in the browser's local storage. The page shares
docs/fonts/Isoglyphs-Regular.woff2 with the explorer (build/build_site.py).

Usage: uv run build/build_editor.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Example for "Load example": the glossed GERD passage from the paper ("Reading in Systems",
# Examples section), which follows the pairing rule. The specimen keeps the chapter's version.
EXAMPLE = (
    "Each government could only infer the true intentions of the others from their actions, since none had access to the others' decision process (black box ■). Information ⓘ was shared at the highest levels of the respective hierarchies, and at first the arrangement between the governments (feedback loop ↺) was stable. It stayed within the tolerance limits of each, absorbing the seasonal changes in the Nile's flow (homeostasis ⇌). Eventually an internal crisis in Sudan disrupted this information sharing. The arrangement became fragile ⊗, schedules started to slip (delay ⇢), and misunderstandings carried over from one season to the next (path dependence ⋔)."
)
from build import preprint  # noqa: E402
from build.tour import inject as inject_tour  # noqa: E402

DOCS = ROOT / "docs"


def payload() -> dict:
    data = json.loads((ROOT / "data" / "dictionary.json").read_text(encoding="utf-8"))
    entries = []
    for e in data["entries"]:
        names = [n.strip() for n in e["term"].split(" / ")]
        # "black box system" is usually written "black box" in prose.
        names += [n[: -len(" system")] for n in names if n.endswith(" system") and n != "complex system"]
        entries.append({
            "id": e["id"], "glyph": e["glyph"], "codepoint": e["codepoint"], "term": e["term"],
            "definition": e["definition"], "family": e["family"], "names": names,
        })
    if len({e["glyph"] for e in entries}) != len(entries):
        raise SystemExit("Duplicate glyphs in data/dictionary.json")
    return {"version": data["version"], "license": data["license"], "entries": entries, "example": EXAMPLE}


def unicode_range(entries: list[dict]) -> str:
    return ", ".join(e["codepoint"] for e in entries)

TOUR = [
    {"title": "The Isoglyphs editor", "text": "Write prose and set isoglyphs inline, next to the concepts they name. Your text stays plain Unicode, so it pastes anywhere."},
    {"sel": "#ed", "title": "Type a colon", "text": "Type : and part of a term, for example :feed. Enter inserts (↺); Shift+Enter pairs it with its term, (feedback loop ↺)."},
    {"sel": "#palette", "title": "Or click a glyph", "text": "All 32 glyphs by family. Click inserts the glyph, shift-click pairs it with its term."},
    {"sel": "#panel", "title": "Checks as you write", "text": "The definition of the glyph at the cursor, the glyphs you have used, first uses that lack their term, and dictionary terms you could gloss."},
    {"sel": ".bar", "title": "Take it with you", "text": "Copy plain text or accessible HTML, or download Markdown. Load example shows a glossed paragraph. Your draft is saved in this browser."},
]


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Isoglyphs editor</title>
<meta name="description" content="Write prose with isoglyphs: type a colon and a term to insert a glyph, check the pairing rule, and export plain text or accessible HTML.">
<style>
@font-face { font-family: "Isoglyphs"; src: url("fonts/Isoglyphs-Regular.woff2") format("woff2"); font-display: swap; unicode-range: __RANGE__; }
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
header nav { margin-left: auto; display: flex; gap: 1rem; }
header nav a[aria-current] { color: var(--ink); text-decoration: none; font-weight: 600; }
main { display: grid; grid-template-columns: minmax(0, 1fr) 22rem; min-height: calc(100vh - 8rem); }
@media (max-width: 960px) { main { grid-template-columns: 1fr; } }
.work { padding: .8rem 1rem 1rem; min-width: 0; }
.palette { display: flex; flex-wrap: wrap; gap: .3rem .8rem; margin-bottom: .6rem; }
.fam { display: flex; flex-wrap: wrap; align-items: center; gap: .15rem; min-width: 0; }
.fam span.lbl { font-size: .75rem; color: var(--muted); margin-right: .2rem; }
.palette button { font-family: var(--glyph); font-size: 1.2rem; line-height: 1; width: 2rem; height: 2rem; padding: 0; }
.palette button:focus-visible { outline: 2px solid var(--accent); }
.bar { display: flex; flex-wrap: wrap; gap: .4rem; align-items: center; margin: .6rem 0; }
.bar .stat { margin-left: auto; color: var(--muted); font-size: .85rem; }
.bar .flash { color: var(--accent); font-size: .85rem; }
.edwrap { position: relative; }
textarea { display: block; width: 100%; min-height: 60vh; resize: vertical; padding: .8rem; border: 1px solid var(--line); background: #fff; color: var(--ink);
  font: 1.05rem/1.6 "Isoglyphs", var(--sans); tab-size: 4; }
textarea:focus { outline: 1px solid var(--ink); outline-offset: -1px; }
.hint { color: var(--muted); font-size: .85rem; margin: .5rem 0 0; }
kbd { font: .8rem ui-monospace, Menlo, monospace; border: 1px solid var(--line); padding: 0 .25rem; }
#menu { position: absolute; z-index: 10; width: 20rem; max-width: calc(100% - 1rem); max-height: 21rem; overflow-y: auto; background: #fff; border: 1px solid var(--ink); margin: 0; padding: .2rem 0; list-style: none; }
#menu[hidden] { display: none; }
#menu li { display: grid; grid-template-columns: 2rem 1fr; align-items: baseline; padding: .2rem .6rem; cursor: pointer; }
#menu li .g { font-size: 1.2rem; text-align: center; }
#menu li .f { display: block; font-size: .75rem; color: var(--muted); }
#menu li[aria-selected="true"] { background: var(--region); }
#menu .foot { display: block; font-size: .75rem; color: var(--muted); border-top: 1px solid var(--line); padding: .3rem .6rem 0; margin-top: .2rem; cursor: default; }
aside { border-left: 1px solid var(--line); padding: 1rem; overflow-y: auto; max-height: calc(100vh - 6rem); position: sticky; top: 0; }
@media (max-width: 960px) { aside { border-left: 0; border-top: 1px solid var(--line); max-height: none; position: static; } }
aside h2 { font-size: .9rem; margin: 1.1rem 0 .4rem; }
aside h2:first-child { margin-top: 0; }
.card { border: 1px solid var(--line); padding: .6rem; }
.card .big { font-family: var(--glyph); font-size: 2.4rem; line-height: 1; float: left; margin: .1rem .6rem 0 0; }
.card .t { font-weight: 600; }
.card .m { color: var(--muted); font-size: .8rem; }
.card p { margin: .4rem 0 0; font-size: .9rem; clear: both; }
.card a { font-size: .85rem; }
.empty { color: var(--muted); font-size: .9rem; margin: 0; }
ul.items { list-style: none; padding: 0; margin: 0; }
ul.items li { display: grid; grid-template-columns: 1.8rem 1fr auto; gap: .4rem; align-items: baseline; padding: .3rem 0; border-bottom: 1px solid var(--line); font-size: .9rem; }
ul.items li .g { font-size: 1.2rem; text-align: center; }
ul.items li .n { color: var(--muted); font-size: .8rem; }
ul.items li .w { display: block; color: #a00; font-size: .8rem; }
ul.items li .acts { display: flex; gap: .25rem; }
ul.items li .acts button { font-size: .8rem; padding: 0 .4rem; }
.sugtop { display: flex; justify-content: space-between; align-items: baseline; }
</style>
</head>
<body>
<header>
  <h1><span class="g" aria-hidden="true">⊕</span>Isoglyphs editor</h1>
  <p>Write prose and set isoglyphs inline, next to the concepts they name.</p>
  <nav aria-label="Pages"><a href="index.html">Explorer</a><a href="editor.html" aria-current="page">Editor</a><a href="learn.html">Learn</a><a href="agent.html">Agent skill</a><button class="tourbtn" id="tourbtn">Tour</button></nav>
</header>
<main>
  <section class="work">
    <div class="palette" id="palette" aria-label="Insert a glyph"></div>
    <div class="edwrap">
      <label for="ed" class="sr">Text</label>
      <textarea id="ed" spellcheck="true" autocomplete="off" aria-autocomplete="list" aria-controls="menu" aria-describedby="hint"
        placeholder="Start writing. Type : followed by part of a term to insert a glyph, for example :feed for (feedback loop ↺)."></textarea>
      <ul id="menu" role="listbox" aria-label="Matching glyphs" hidden></ul>
    </div>
    <p class="hint" id="hint">Type <kbd>:</kbd> and part of a term, then <kbd>Enter</kbd> to insert the glyph, “(↺)”, or <kbd>Shift</kbd>+<kbd>Enter</kbd> to pair it with its term, “(feedback loop ↺)”. In the palette, click and shift-click do the same. Pair each glyph with its term on first use.</p>
    <div class="bar">
      <button id="copytext" title="Plain Unicode text; also valid Markdown">Copy text</button>
      <button id="copyhtml" title="HTML with role=img and aria-label on every glyph">Copy HTML</button>
      <button id="download">Download .md</button>
      <button id="example">Load example</button>
      <button id="clear">Clear</button>
      <span class="flash" id="flash" role="status"></span>
      <span class="stat" id="stat"></span>
    </div>
  </section>
  <aside id="panel" aria-label="About this text">
    <h2>At the cursor</h2><div id="here"></div>
    <h2>Glyphs in this text</h2><div id="used"></div>
    <div class="sugtop"><h2>Terms you could gloss</h2><button id="glossall" hidden>Gloss all</button></div><div id="sugs"></div>
  </aside>
</main>
<footer>
  Isoglyphs dictionary version <span id="ver"></span>, <span id="lic"></span>. Glyphs are inserted as standard Unicode characters, so text copied from here stays readable without the Isoglyphs font. Your draft is saved in this browser only.
</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
"use strict";
const D = JSON.parse(document.getElementById("data").textContent);
const E = D.entries;
const BY_GLYPH = new Map(E.map(e => [e.glyph, e]));
const FAMS = [...new Set(E.map(e => e.family))];
// Short form for pairing: "black box", not "black box system" (skills/isoglyphs-gloss).
const short = e => e.names.find(n => e.term.split(" / ").every(t => t !== n)) || e.names[0];
const ta = document.getElementById("ed");
const menu = document.getElementById("menu");
const KEY = "isoglyphs-editor-draft";
document.getElementById("ver").textContent = D.version;
document.getElementById("lic").textContent = D.license;

function el(tag, attrs = {}, ...kids) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else if (v !== null && v !== undefined && v !== false) n.setAttribute(k, v === true ? "" : v);
  }
  for (const k of kids.flat(Infinity)) if (k !== null && k !== undefined && k !== false) n.append(k);
  return n;
}
const escRx = s => s.replace(/[.*+?^${}()|[\\]\\\\]/g, "\\\\$&");

// A term in prose: case-insensitive, hyphen or space, -ise/-ize spellings, simple plurals.
for (const e of E) {
  const alts = e.names.map(n => escRx(n.toLowerCase())
    .replace(/[-\\s]+/g, "[-\\\\s]+")
    .replace(/i[sz](ation|ed?|ing)\\b/g, "i[sz]$1"));
  e.rx = new RegExp("(?<![\\\\p{L}\\\\p{N}])(?:" + alts.join("|") + ")(?:s|es)?(?![\\\\p{L}\\\\p{N}])", "giu");
}

// ---------- inserting ----------
function insert(text, start = ta.selectionStart, end = ta.selectionEnd) {
  ta.focus();
  ta.setSelectionRange(start, end);
  // execCommand keeps the browser's undo history; fall back where it is gone.
  if (!document.execCommand || !document.execCommand("insertText", false, text)) {
    ta.setRangeText(text, start, end, "end");
    changed();
  }
}
// House form (ACCESSIBILITY.md, skills/isoglyphs-gloss): "(fragile ⊗)" on first use,
// "(⊗)" later. Inside parentheses or next to another glyph (a combination), the bare glyph.
function insertEntry(e, withTerm, start = ta.selectionStart, end = ta.selectionEnd) {
  const before = ta.value.slice(0, start), after = ta.value.slice(end);
  const prev = before.trimEnd().slice(-1);
  const bare = prev === "(" || BY_GLYPH.has(prev) || after.startsWith(")");
  const body = (withTerm ? short(e) + " " : "") + e.glyph;
  const pad = /[\\p{L}\\p{N}.,;:!?)\\]]$/u.test(before) || (bare && BY_GLYPH.has(before.slice(-1))) ? " " : "";
  insert(pad + (bare ? body : "(" + body + ")"), start, end);
}

// ---------- palette ----------
const palette = document.getElementById("palette");
for (const f of FAMS) {
  palette.append(el("div", { class: "fam", role: "group", "aria-label": f },
    el("span", { class: "lbl", "aria-hidden": "true" }, f),
    E.filter(e => e.family === f).map(e => el("button", {
      type: "button", title: `${e.term} (shift-click: pair with term)`, "aria-label": `Insert ${e.term}`,
      // keep the textarea's selection when the button is pressed
      onmousedown: ev => ev.preventDefault(),
      // before the first click into the text, add to the end of the draft
      onclick: ev => { const p = touched ? null : ta.value.length; insertEntry(e, ev.shiftKey, p ?? ta.selectionStart, p ?? ta.selectionEnd); },
      onmouseenter: () => showCard(e, "palette"), onfocus: () => showCard(e, "palette"),
      onmouseleave: updateHere, onblur: updateHere,
    }, e.glyph))));
}

// ---------- ":" menu ----------
const M = { open: false, start: 0, items: [], i: 0, dismissed: -1 };
function search(q) {
  if (q && !/\\p{L}/u.test(q)) return [];
  q = q.toLowerCase().replace(/-/g, " ");
  const scored = [];
  E.forEach((e, idx) => {
    const t = e.term.toLowerCase().replace(/-/g, " ");
    let s = null;
    if (!q) s = idx;
    else if (t.startsWith(q)) s = 0;
    else if (t.split(/[\\s\\/]+/).some(w => w.startsWith(q))) s = 100;
    else if (t.includes(q)) s = 200;
    else if (q.length >= 3 && (e.family.includes(q) || e.definition.toLowerCase().includes(q))) s = 300;
    if (s !== null) scored.push([s + idx / 100, e]);
  });
  return scored.sort((a, b) => a[0] - b[0]).map(x => x[1]);
}
function trigger() {
  const c = ta.selectionStart;
  if (c !== ta.selectionEnd) return null;
  const m = /(?:^|[^\\p{L}\\p{N}:])(:(\\p{L}[\\p{L}\\-]{0,30}))$/u.exec(ta.value.slice(Math.max(0, c - 40), c));
  return m ? { start: c - m[1].length, q: m[2] } : null;
}
function refreshMenu() {
  const t = trigger();
  if (!t) { M.dismissed = -1; return closeMenu(); }
  if (t.start === M.dismissed) return closeMenu();
  const items = search(t.q);
  if (!items.length) return closeMenu();
  const same = M.open && M.start === t.start && M.items.length === items.length && M.items.every((e, k) => e === items[k]);
  Object.assign(M, { open: true, start: t.start, items, i: same ? M.i : 0 });
  drawMenu();
  placeMenu(t.start);
}
function drawMenu() {
  menu.replaceChildren(...M.items.map((e, k) => el("li", {
    role: "option", id: "opt-" + k, "aria-selected": k === M.i ? "true" : "false",
    onmousedown: ev => { ev.preventDefault(); choose(k, ev.shiftKey); },
  }, el("span", { class: "g" }, e.glyph), el("span", {}, el("span", { class: "t" }, e.term), el("span", { class: "f" }, e.family)))),
  el("li", { class: "foot", "aria-hidden": "true" }, "Enter: (glyph) · Shift+Enter: (term glyph) · Esc: close"));
  menu.hidden = false;
  ta.setAttribute("aria-expanded", "true");
  ta.setAttribute("aria-activedescendant", "opt-" + M.i);
  menu.querySelector('[aria-selected="true"]')?.scrollIntoView({ block: "nearest" });
  showCard(M.items[M.i], "menu");
}
function closeMenu() {
  if (!M.open) return;
  M.open = false;
  menu.hidden = true;
  ta.setAttribute("aria-expanded", "false");
  ta.removeAttribute("aria-activedescendant");
  updateHere();
}
function choose(k, withTerm) {
  const e = M.items[k], start = M.start, end = ta.selectionStart;
  closeMenu();
  insertEntry(e, withTerm, start, end);
}
// Caret position via a mirror element with the textarea's text metrics.
function placeMenu(pos) {
  const cs = getComputedStyle(ta);
  const mirror = el("div");
  for (const p of ["boxSizing", "width", "paddingTop", "paddingRight", "paddingBottom", "paddingLeft",
    "borderTopWidth", "borderRightWidth", "borderBottomWidth", "borderLeftWidth", "fontFamily", "fontSize",
    "fontWeight", "fontStyle", "lineHeight", "letterSpacing", "wordSpacing", "textTransform", "tabSize"]) mirror.style[p] = cs[p];
  Object.assign(mirror.style, { position: "absolute", visibility: "hidden", whiteSpace: "pre-wrap", overflowWrap: "break-word", top: "0", left: "0", borderStyle: "solid" });
  mirror.textContent = ta.value.slice(0, pos);
  const mark = el("span", {}, "\\u200b");
  mirror.append(mark);
  ta.parentNode.append(mirror);
  const lh = parseFloat(cs.lineHeight) || 24;
  const top = mark.offsetTop - ta.scrollTop + lh + 4;
  const left = mark.offsetLeft - ta.scrollLeft;
  mirror.remove();
  menu.style.top = Math.max(0, Math.min(top, ta.clientHeight + 8)) + "px";
  menu.style.left = Math.max(0, Math.min(left, ta.offsetWidth - menu.offsetWidth - 4)) + "px";
}
ta.addEventListener("keydown", ev => {
  if (!M.open) return;
  if (ev.key === "ArrowDown" || ev.key === "ArrowUp") {
    ev.preventDefault();
    M.i = (M.i + (ev.key === "ArrowDown" ? 1 : -1) + M.items.length) % M.items.length;
    drawMenu();
  } else if (ev.key === "Enter" || ev.key === "Tab") {
    ev.preventDefault();
    choose(M.i, ev.shiftKey);
  } else if (ev.key === "Escape") {
    ev.preventDefault();
    M.dismissed = M.start;
    closeMenu();
  }
});
ta.addEventListener("blur", () => setTimeout(() => { if (document.activeElement !== ta) closeMenu(); }, 0));
ta.addEventListener("scroll", () => { if (M.open) placeMenu(M.start); });

// ---------- side panel ----------
function showCard(e, from) {
  const here = document.getElementById("here");
  here.replaceChildren(el("div", { class: "card" },
    el("span", { class: "big", "aria-hidden": "true" }, e.glyph),
    el("div", { class: "t" }, e.term),
    el("div", { class: "m" }, `${e.codepoint} · ${e.family}`),
    el("p", {}, e.definition),
    el("p", {}, el("a", { href: "index.html#" + e.id }, "Open in the explorer ↗"))));
}
function updateHere() {
  if (M.open) return showCard(M.items[M.i], "menu");
  const v = ta.value, c = ta.selectionStart;
  const e = BY_GLYPH.get(v[c - 1]) || BY_GLYPH.get(v[c]);
  if (e) return showCard(e, "caret");
  document.getElementById("here").replaceChildren(el("p", { class: "empty" }, "Place the cursor next to a glyph, or point at one in the palette, to see its definition."));
}
function select(start, end) {
  ta.focus();
  ta.setSelectionRange(start, end);
}
function analyse() {
  const v = ta.value, low = v.toLowerCase();
  // Glyphs used, in order of first appearance.
  const first = new Map(), count = new Map();
  for (let i = 0; i < v.length; i++) {
    const e = BY_GLYPH.get(v[i]);
    if (!e) continue;
    if (!first.has(e)) first.set(e, i);
    count.set(e, (count.get(e) || 0) + 1);
  }
  const used = document.getElementById("used");
  if (!first.size) used.replaceChildren(el("p", { class: "empty" }, "No glyphs yet."));
  else used.replaceChildren(el("ul", { class: "items" }, [...first].map(([e, i]) => {
    // Pairing rule: on first use the term appears in the prose next to the glyph.
    const near = v.slice(Math.max(0, i - 90), i + 90);
    e.rx.lastIndex = 0;
    const paired = e.rx.test(near);
    return el("li", { class: paired ? "" : "warn" },
      el("span", { class: "g", "aria-hidden": "true" }, e.glyph),
      el("span", {}, e.term, " ", el("span", { class: "n" }, "×" + count.get(e)),
        paired ? null : el("span", { class: "w" }, "First use has no term next to it.")),
      el("span", { class: "acts" },
        el("button", { title: "Select the first use", onclick: () => select(i, i + 1) }, "find"),
        paired ? null : el("button", { title: `Pair it: (${short(e)} ${e.glyph})`, onclick: () => v[i - 1] === "(" ? insert(short(e) + " ", i, i) : insert(`(${short(e)} ${e.glyph})`, i, i + 1) }, "add term")));
  })));
  // Dictionary terms in the prose whose glyph is not used yet: offer to gloss the first mention.
  const hits = [];
  for (const e of E) {
    e.rx.lastIndex = 0;
    let m;
    while ((m = e.rx.exec(low))) hits.push({ e, start: m.index, end: m.index + m[0].length });
  }
  hits.sort((a, b) => a.start - b.start || (b.end - b.start) - (a.end - a.start));
  const kept = [], seen = new Set();
  let reach = -1;
  for (const h of hits) {
    if (h.start < reach) continue; // inside a longer term (variety in requisite variety)
    reach = h.end;
    if (!first.has(h.e) && !seen.has(h.e)) { seen.add(h.e); kept.push(h); }
  }
  const sugs = document.getElementById("sugs");
  document.getElementById("glossall").hidden = kept.length < 2;
  if (!kept.length) sugs.replaceChildren(el("p", { class: "empty" }, "No unglossed dictionary terms found."));
  else sugs.replaceChildren(el("ul", { class: "items" }, kept.map(h => el("li", {},
    el("span", { class: "g", "aria-hidden": "true" }, h.e.glyph),
    el("span", {}, el("q", {}, v.slice(h.start, h.end)), " ", el("span", { class: "n" }, h.e.term)),
    el("span", { class: "acts" },
      el("button", { title: "Select it in the text", onclick: () => select(h.start, h.end) }, "find"),
      el("button", { title: `Insert (${h.e.glyph}) after it`, onclick: () => insert(` (${h.e.glyph})`, h.end, h.end) }, "add " + h.e.glyph))))));
  analyse.kept = kept;
  const words = (v.match(/[\\p{L}\\p{N}’'-]+/gu) || []).length;
  const glyphs = [...count.values()].reduce((a, b) => a + b, 0);
  document.getElementById("stat").textContent = `${words} words · ${glyphs} glyphs · ${first.size} of ${E.length} concepts`;
}
document.getElementById("glossall").addEventListener("click", () => {
  for (const h of [...analyse.kept].reverse()) insert(` (${h.e.glyph})`, h.end, h.end);
});

// ---------- saving and exporting ----------
let saveTimer = 0;
function changed() {
  refreshMenu();
  analyse();
  updateHere();
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => { try { localStorage.setItem(KEY, ta.value); } catch (_) {} }, 300);
}
ta.addEventListener("input", changed);
addEventListener("pagehide", () => { try { localStorage.setItem(KEY, ta.value); } catch (_) {} });
ta.addEventListener("click", () => { refreshMenu(); updateHere(); });
ta.addEventListener("keyup", ev => {
  if (["ArrowLeft", "ArrowRight", "Home", "End", "PageUp", "PageDown"].includes(ev.key) || (!M.open && ev.key.startsWith("Arrow"))) { refreshMenu(); updateHere(); }
});
let touched = false;
ta.addEventListener("focus", () => { touched = true; });

const escHtml = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
function toHtml(v) {
  return v.trim().split(/\\n\\s*\\n/).map(p => "<p>" + [...p.trim()].map(ch => {
    const e = BY_GLYPH.get(ch);
    return e ? `<span class="iso" role="img" aria-label="${escHtml(e.term)}">${ch}</span>` : escHtml(ch);
  }).join("").replace(/\\n/g, "<br>\\n") + "</p>").join("\\n\\n") + "\\n";
}
let flashTimer = 0;
function flash(msg) {
  const f = document.getElementById("flash");
  f.textContent = msg;
  clearTimeout(flashTimer);
  flashTimer = setTimeout(() => { f.textContent = ""; }, 2200);
}
async function copy(text, what) {
  try { await navigator.clipboard.writeText(text); flash(what + " copied"); }
  catch (_) {
    const t = el("textarea", { style: "position:fixed;opacity:0" });
    t.value = text; document.body.append(t); t.select();
    const ok = document.execCommand("copy"); t.remove();
    flash(ok ? what + " copied" : "Copy failed; select the text and copy it by hand");
  }
}
document.getElementById("copytext").addEventListener("click", () => copy(ta.value, "Text"));
document.getElementById("copyhtml").addEventListener("click", () => copy(toHtml(ta.value), "HTML"));
document.getElementById("download").addEventListener("click", () => {
  const a = el("a", { href: URL.createObjectURL(new Blob([ta.value], { type: "text/markdown;charset=utf-8" })), download: "isoglyphs-text.md" });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
});
document.getElementById("example").addEventListener("click", () => {
  if (ta.value.trim() && !confirm("Replace your text with the example paragraph?")) return;
  select(0, ta.value.length);
  insert(D.example);
  select(0, 0);
  ta.scrollTop = 0;
});
document.getElementById("clear").addEventListener("click", () => {
  if (ta.value.trim() && !confirm("Clear the whole text?")) return;
  select(0, ta.value.length);
  insert("");
});

try { ta.value = localStorage.getItem(KEY) || ""; } catch (_) {}
analyse();
updateHere();
</script>
</body>
</html>
"""


def main() -> int:
    data = payload()
    page = PAGE.replace("__RANGE__", unicode_range(data["entries"]))
    page = page.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    DOCS.mkdir(exist_ok=True)
    if not (DOCS / "fonts" / "Isoglyphs-Regular.woff2").exists():
        raise SystemExit("docs/fonts/Isoglyphs-Regular.woff2 is missing; run build/build_site.py first")
    page = inject_tour(preprint.inject(page), "isoglyphs-tour-editor", TOUR)
    (DOCS / "editor.html").write_text(page, encoding="utf-8")
    print(f"Wrote {(DOCS / 'editor.html').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

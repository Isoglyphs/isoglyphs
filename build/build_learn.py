"""Build the Isoglyphs learning page for GitHub Pages.

Writes docs/learn.html: a single page, no external dependencies, for learning
the 32 glyphs by practice.

  - three drills: name the glyph (glyph -> term), find the glyph (term -> glyph),
    and match the definition (definition -> glyph)
  - wrong choices are drawn from the same look-alike group (tools/confusability.py
    GROUPS) and family first, so practice trains the distinctions that matter
  - glyphs can be shown large or at text size inside a sentence
  - spaced practice: each glyph sits in a box from 0 to 4 per drill; mistakes send
    it back to 0, and lower boxes come up more often
  - every answer is logged in the browser (target, choices, answer, response time)
    and can be downloaded as CSV; the page sends nothing anywhere

Usage: uv run build/build_learn.py   (after build/build_site.py, which copies the font)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from build import preprint  # noqa: E402
from build.tour import inject as inject_tour  # noqa: E402
from tools.confusability import GROUPS  # noqa: E402

DOCS = ROOT / "docs"


def payload() -> dict:
    data = json.loads((ROOT / "data" / "dictionary.json").read_text(encoding="utf-8"))
    ids = {e["id"] for e in data["entries"]}
    for g, members in GROUPS.items():
        if unknown := set(members) - ids:
            raise SystemExit(f"Look-alike group {g!r} names unknown entries: {', '.join(sorted(unknown))}")
    entries = [{
        "id": e["id"], "glyph": e["glyph"], "codepoint": e["codepoint"], "term": e["term"],
        "definition": e["definition"], "family": e["family"],
    } for e in data["entries"]]
    return {"version": data["version"], "license": data["license"], "entries": entries, "groups": GROUPS}

TOUR = [
    {"title": "Learn the isoglyphs", "text": "Short drills that teach the 32 glyphs, with most practice on the ones you find hardest."},
    {"sel": ".drills", "title": "Three drills", "text": "Name a glyph, find the glyph for a term, or match a definition to its glyph."},
    {"sel": ".controls", "title": "Make it harder", "text": "Practise one family or look-alike group, show glyphs at text size, and keep look-alike choices on to train the fine distinctions."},
    {"sel": ".quiz", "title": "Answer", "text": "Click an answer or press 1 to 4, then Enter for the next one. Mistakes show the two glyphs side by side."},
    {"sel": "aside", "title": "Your progress", "text": "Darker glyphs are better known; the list shows what you mix up most. Answers stay in this browser, and you can download them as CSV."},
]


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Isoglyphs learning</title>
<meta name="description" content="Learn the 32 isoglyphs by practice: name the glyph, find the glyph, match the definition, with look-alike choices and spaced repetition.">
<style>
@font-face { font-family: "Isoglyphs"; src: url("fonts/Isoglyphs-Regular.woff2") format("woff2"); font-display: swap; unicode-range: __RANGE__; }
:root {
  --ink: #000; --muted: #555; --line: #ccc; --paper: #fff; --region: #f4f4f4; --accent: #0645ad;
  --ok: #0a6b2d; --bad: #a00;
  --sans: system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
  --glyph: "Isoglyphs", "STIX Two Math", "Cambria Math", "Apple Symbols", serif;
}
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--paper); color: var(--ink); font: 16px/1.5 var(--sans); }
a { color: var(--accent); }
.g { font-family: var(--glyph); }
button, select { font: inherit; font-size: .9rem; color: inherit; background: #fff; border: 1px solid var(--line); padding: .1rem .5rem; cursor: pointer; }
button:hover { border-color: var(--ink); }
header { display: flex; flex-wrap: wrap; gap: .5rem 1.5rem; align-items: baseline; padding: .8rem 1rem; border-bottom: 1px solid var(--line); }
header h1 { font-size: 1.25rem; margin: 0; }
header h1 .g { margin-right: .3rem; }
header p { margin: 0; color: var(--muted); }
header nav { margin-left: auto; display: flex; gap: 1rem; }
header nav a[aria-current] { color: var(--ink); text-decoration: none; font-weight: 600; }
.controls { display: flex; flex-wrap: wrap; gap: .5rem 1.2rem; align-items: center; padding: .6rem 1rem; border-bottom: 1px solid var(--line); }
.controls label { font-size: .9rem; color: var(--muted); }
.drills { display: flex; gap: .25rem; }
.drills button[aria-pressed="true"] { background: var(--ink); color: #fff; border-color: var(--ink); }
main { display: grid; grid-template-columns: minmax(0, 1fr) 22rem; min-height: calc(100vh - 9rem); }
@media (max-width: 900px) { main { grid-template-columns: 1fr; } }
.quiz { padding: 1.5rem 1rem; max-width: 44rem; width: 100%; margin: 0 auto; }
.ask { color: var(--muted); font-size: .9rem; margin: 0 0 .5rem; }
.prompt { min-height: 7rem; display: flex; align-items: center; justify-content: center; text-align: center; border: 1px solid var(--line); padding: 1rem; margin-bottom: 1rem; }
.prompt .big { font-family: var(--glyph); font-size: 6rem; line-height: 1; }
.prompt .inline { font-size: 1rem; }
.prompt .term { font-size: 1.6rem; font-weight: 600; }
.prompt .def { font-size: 1.05rem; text-align: left; }
.options { display: grid; grid-template-columns: 1fr 1fr; gap: .5rem; }
.options button { text-align: left; padding: .6rem .8rem; font-size: 1rem; display: flex; gap: .6rem; align-items: center; min-height: 3.2rem; }
.options button .k { color: var(--muted); font-size: .8rem; }
.options.glyphs button { justify-content: center; }
.options.glyphs button .g { font-size: 2.4rem; line-height: 1; }
.options.glyphs.small button .g { font-size: 1rem; }
.options button.right { border: 2px solid var(--ok); }
.options button.wrong { border: 2px solid var(--bad); }
.options button:disabled { cursor: default; color: inherit; }
.result { margin-top: 1rem; border-left: 3px solid var(--line); padding: .3rem .8rem; }
.result[hidden] { display: none; }
.result .v { font-weight: 600; }
.result .v.ok { color: var(--ok); }
.result .v.bad { color: var(--bad); }
.result .pair { display: flex; gap: 1.5rem; margin: .5rem 0; }
.result .pair div { text-align: center; font-size: .85rem; }
.result .pair .g { display: block; font-size: 3rem; line-height: 1.1; }
.result p { margin: .3rem 0; font-size: .95rem; }
.next { margin-top: .8rem; }
.hint { color: var(--muted); font-size: .85rem; }
kbd { font: .8rem ui-monospace, Menlo, monospace; border: 1px solid var(--line); padding: 0 .25rem; }
aside { border-left: 1px solid var(--line); padding: 1rem; }
@media (max-width: 900px) { aside { border-left: 0; border-top: 1px solid var(--line); } }
aside h2 { font-size: .9rem; margin: 1.1rem 0 .4rem; }
aside h2:first-child { margin-top: 0; }
.grid { display: grid; grid-template-columns: repeat(8, 1fr); gap: 2px; }
.grid span { font-family: var(--glyph); text-align: center; font-size: 1.2rem; padding: .15rem 0; border: 1px solid var(--line); }
.grid .b1 { background: #e8eef9; } .grid .b2 { background: #c9d7f0; } .grid .b3 { background: #9db6e3; } .grid .b4 { background: #6b8fd0; color: #fff; }
.grid .out { opacity: .25; }
.legend { font-size: .8rem; color: var(--muted); margin: .3rem 0 0; }
.stats p { margin: .2rem 0; font-size: .9rem; }
ul.conf { list-style: none; padding: 0; margin: 0; font-size: .9rem; }
ul.conf li { padding: .15rem 0; border-bottom: 1px solid var(--line); }
ul.conf .g { font-size: 1.15rem; }
.empty { color: var(--muted); font-size: .9rem; margin: 0; }
.acts { display: flex; flex-wrap: wrap; gap: .4rem; margin-top: .6rem; }
footer { padding: 1rem; color: var(--muted); font-size: .85rem; border-top: 1px solid var(--line); }
</style>
</head>
<body>
<header>
  <h1><span class="g" aria-hidden="true">⊕</span>Isoglyphs learning</h1>
  <p>Learn the 32 glyphs by practice.</p>
  <nav aria-label="Pages"><a href="index.html">Explorer</a><a href="editor.html">Editor</a><a href="learn.html" aria-current="page">Learn</a><a href="agent.html">Agent skill</a><button class="tourbtn" id="tourbtn">Tour</button></nav>
</header>
<div class="controls">
  <div class="drills" role="group" aria-label="Drill">
    <button data-drill="name" aria-pressed="true">Name the glyph</button>
    <button data-drill="find" aria-pressed="false">Find the glyph</button>
    <button data-drill="define" aria-pressed="false">Match the definition</button>
  </div>
  <label>Glyphs <select id="set"></select></label>
  <label><input type="checkbox" id="small"> text size</label>
  <label><input type="checkbox" id="alike" checked> look-alike choices</label>
</div>
<main>
  <section class="quiz" aria-live="polite">
    <p class="ask" id="ask"></p>
    <div class="prompt" id="prompt"></div>
    <div class="options" id="options"></div>
    <div class="result" id="result" hidden></div>
    <p class="hint">Answer with <kbd>1</kbd>–<kbd>4</kbd>, continue with <kbd>Enter</kbd>.</p>
  </section>
  <aside>
    <h2>Progress in this drill</h2>
    <div class="grid" id="grid"></div>
    <p class="legend">Darker means better known. A glyph counts as learned after three right answers in a row.</p>
    <h2>Statistics</h2>
    <div class="stats" id="stats"></div>
    <h2>Most often confused</h2>
    <div id="conf"></div>
    <div class="acts">
      <button id="export" title="Every answer: time, drill, target, choices, answer, response time">Download answers (CSV)</button>
      <button id="reset">Reset progress</button>
    </div>
  </aside>
</main>
<footer>
  Isoglyphs dictionary version <span id="ver"></span>, <span id="lic"></span>. Progress and answers are kept in this browser only.
</footer>
<script id="data" type="application/json">__DATA__</script>
<script>
"use strict";
const D = JSON.parse(document.getElementById("data").textContent);
const E = D.entries, BY = Object.fromEntries(E.map(e => [e.id, e]));
const GROUP_OF = {};
for (const [g, ids] of Object.entries(D.groups)) for (const id of ids) GROUP_OF[id] = g;
const KEY = "isoglyphs-learn";
const DRILLS = {
  name: "Which concept does this glyph stand for?",
  find: "Which glyph stands for this concept?",
  define: "Which glyph matches this definition?",
};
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
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---------- stored state ----------
let S = { boxes: {}, trials: [], settings: {} };
try { Object.assign(S, JSON.parse(localStorage.getItem(KEY)) || {}); } catch (_) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (_) {} };
const settings = Object.assign({ drill: "name", set: "all", small: false, alike: true }, S.settings);
const box = id => (S.boxes[settings.drill] || {})[id] || 0;
function setBox(id, b) { (S.boxes[settings.drill] ||= {})[id] = b; }

// ---------- sets ----------
const SETS = [["all", "All 32", E.map(e => e.id)]];
for (const [g, ids] of Object.entries(D.groups)) SETS.push(["group:" + g, `Look-alikes: ${g}`, ids]);
for (const f of [...new Set(E.map(e => e.family))]) SETS.push(["family:" + f, `Family: ${f}`, E.filter(e => e.family === f).map(e => e.id)]);
const setSel = document.getElementById("set");
for (const [v, label, ids] of SETS) setSel.append(el("option", { value: v }, `${label} (${ids.length})`));
const pool = () => (SETS.find(s => s[0] === settings.set) || SETS[0])[2];

// ---------- choosing a question ----------
const WEIGHT = [16, 8, 4, 2, 1];
let Q = null, last = null;
function pick() {
  const ids = pool().filter(id => id !== last || pool().length === 1);
  let r = Math.random() * ids.reduce((s, id) => s + WEIGHT[box(id)], 0);
  for (const id of ids) if ((r -= WEIGHT[box(id)]) < 0) return id;
  return ids[ids.length - 1];
}
function distractors(id) {
  const t = BY[id], others = E.filter(e => e.id !== id);
  let near = [];
  if (settings.alike) {
    const g = GROUP_OF[id];
    near = shuffle(others.filter(e => (g && GROUP_OF[e.id] === g) || e.family === t.family));
  }
  const rest = shuffle(others.filter(e => !near.includes(e)));
  return [...near, ...rest].slice(0, 3);
}
function ask() {
  const id = pick();
  last = id;
  Q = { id, options: shuffle([BY[id], ...distractors(id)]), t0: performance.now(), answered: false };
  draw();
}

// ---------- drawing ----------
function draw() {
  const t = BY[Q.id], d = settings.drill;
  document.getElementById("ask").textContent = DRILLS[d];
  const prompt = document.getElementById("prompt");
  if (d === "name") prompt.replaceChildren(settings.small
    ? el("p", { class: "inline" }, "In the passage the structure is marked ( ", el("span", { class: "g" }, t.glyph), " ) on its first appearance.")
    : el("span", { class: "big", "aria-label": "glyph " + t.codepoint }, t.glyph));
  else if (d === "find") prompt.replaceChildren(el("span", { class: "term" }, t.term));
  else prompt.replaceChildren(el("p", { class: "def" }, t.definition));
  const opts = document.getElementById("options");
  opts.className = "options" + (d === "name" ? "" : " glyphs") + (settings.small && d !== "name" ? " small" : "");
  opts.replaceChildren(...Q.options.map((e, k) => el("button", { "data-id": e.id, onclick: () => answer(k) },
    el("span", { class: "k" }, k + 1),
    d === "name" ? el("span", {}, e.term) : el("span", { class: "g" }, e.glyph))));
  document.getElementById("result").hidden = true;
  Q.t0 = performance.now();
}
function answer(k) {
  if (!Q || Q.answered) return;
  Q.answered = true;
  const ms = Math.round(performance.now() - Q.t0);
  const chosen = Q.options[k], t = BY[Q.id], ok = chosen.id === t.id;
  setBox(t.id, ok ? Math.min(4, box(t.id) + 1) : 0);
  S.trials.push({ time: new Date().toISOString(), drill: settings.drill, size: settings.small ? "text" : "large",
    alike: settings.alike, target: t.id, options: Q.options.map(e => e.id), answer: chosen.id, correct: ok, ms });
  if (S.trials.length > 20000) S.trials.splice(0, S.trials.length - 20000);
  save();
  for (const b of document.querySelectorAll("#options button")) {
    b.disabled = true;
    if (b.dataset.id === t.id) b.classList.add("right");
    else if (b.dataset.id === chosen.id) b.classList.add("wrong");
  }
  const res = document.getElementById("result");
  res.replaceChildren(
    el("p", { class: "v " + (ok ? "ok" : "bad") }, ok ? "Right." : "Not quite."),
    el("div", { class: "pair" },
      el("div", {}, el("span", { class: "g" }, t.glyph), t.term),
      ok ? null : el("div", {}, el("span", { class: "g" }, chosen.glyph), "you chose: " + chosen.term)),
    el("p", {}, t.definition),
    el("p", {}, el("a", { href: "index.html#" + t.id }, "Open in the explorer")),
    el("button", { class: "next", onclick: ask }, "Next →"));
  res.hidden = false;
  res.querySelector(".next").focus();
  progress();
}
function progress() {
  const inSet = new Set(pool());
  document.getElementById("grid").replaceChildren(...E.map(e => el("span", {
    class: "b" + box(e.id) + (inSet.has(e.id) ? "" : " out"), title: `${e.term}: box ${box(e.id)} of 4`,
  }, e.glyph)));
  const learned = pool().filter(id => box(id) >= 3).length;
  const mine = S.trials.filter(t => t.drill === settings.drill);
  const recent = mine.slice(-50);
  const times = recent.filter(t => t.correct).map(t => t.ms).sort((a, b) => a - b);
  const median = times.length ? times[Math.floor(times.length / 2)] : null;
  document.getElementById("stats").replaceChildren(
    el("p", {}, `Learned: ${learned} of ${pool().length} in this set`),
    el("p", {}, `Answers in this drill: ${mine.length}`),
    recent.length ? el("p", {}, `Last ${recent.length}: ${Math.round(100 * recent.filter(t => t.correct).length / recent.length)}% right` +
      (median !== null ? `, median ${(median / 1000).toFixed(1)} s when right` : "")) : "");
  const pairs = new Map();
  for (const t of S.trials) if (!t.correct) {
    const k = [t.target, t.answer].sort().join("|");
    pairs.set(k, (pairs.get(k) || 0) + 1);
  }
  const top = [...pairs].sort((a, b) => b[1] - a[1]).slice(0, 6);
  document.getElementById("conf").replaceChildren(top.length
    ? el("ul", { class: "conf" }, top.map(([k, n]) => { const [a, b] = k.split("|").map(id => BY[id]);
        return el("li", {}, el("span", { class: "g" }, a.glyph), ` ${a.term} / `, el("span", { class: "g" }, b.glyph), ` ${b.term} ×${n}`); }))
    : el("p", { class: "empty" }, "No mix-ups yet."));
}

// ---------- controls ----------
function applySettings() {
  S.settings = settings;
  save();
  for (const b of document.querySelectorAll(".drills button")) b.setAttribute("aria-pressed", b.dataset.drill === settings.drill);
  setSel.value = settings.set;
  document.getElementById("small").checked = settings.small;
  document.getElementById("alike").checked = settings.alike;
  progress();
  ask();
}
for (const b of document.querySelectorAll(".drills button")) b.addEventListener("click", () => { settings.drill = b.dataset.drill; applySettings(); });
setSel.addEventListener("change", () => { settings.set = setSel.value; applySettings(); });
document.getElementById("small").addEventListener("change", ev => { settings.small = ev.target.checked; applySettings(); });
document.getElementById("alike").addEventListener("change", ev => { settings.alike = ev.target.checked; applySettings(); });
document.addEventListener("keydown", ev => {
  if (ev.target.closest && ev.target.closest("select, input")) return;
  if (!Q) return;
  if (!Q.answered && /^[1-4]$/.test(ev.key)) { ev.preventDefault(); answer(+ev.key - 1); }
  else if (Q.answered && ev.key === "Enter" && !(ev.target.classList && ev.target.classList.contains("next"))) { ev.preventDefault(); ask(); }
});
document.getElementById("export").addEventListener("click", () => {
  const cols = ["time", "drill", "size", "alike", "target", "options", "answer", "correct", "ms"];
  const csv = [cols.join(",")].concat(S.trials.map(t => cols.map(c => {
    const v = Array.isArray(t[c]) ? t[c].join(" ") : String(t[c]);
    return /[",\\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
  }).join(","))).join("\\n") + "\\n";
  const a = el("a", { href: URL.createObjectURL(new Blob([csv], { type: "text/csv" })), download: "isoglyphs-answers.csv" });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
});
document.getElementById("reset").addEventListener("click", () => {
  if (!confirm("Forget all progress and logged answers in this browser?")) return;
  S = { boxes: {}, trials: [], settings };
  save();
  applySettings();
});
if (!SETS.some(s => s[0] === settings.set)) settings.set = "all";
applySettings();
</script>
</body>
</html>
"""


def main() -> int:
    data = payload()
    if not (DOCS / "fonts" / "Isoglyphs-Regular.woff2").exists():
        raise SystemExit("docs/fonts/Isoglyphs-Regular.woff2 is missing; run build/build_site.py first")
    page = PAGE.replace("__RANGE__", ", ".join(e["codepoint"] for e in data["entries"]))
    page = page.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    page = inject_tour(preprint.inject(page), "isoglyphs-tour-learn", TOUR)
    (DOCS / "learn.html").write_text(page, encoding="utf-8")
    print(f"Wrote {(DOCS / 'learn.html').relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

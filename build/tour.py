"""First-visit tour shared by the docs/ pages (explorer, editor, learning).

Each page calls inject(page, key, steps): the tour starts on a reader's first
visit (remembered in local storage under `key`), and a "Tour" button in the
header replays it. Add ?notour to a page URL to suppress it (used when
recording the README media). No dependencies.
"""
from __future__ import annotations

import json

CSS = """
.tour-spot { position: fixed; z-index: 1000; border-radius: 4px; box-shadow: 0 0 0 9999px rgba(0, 0, 0, .45); pointer-events: none; transition: all .2s; }
.tour-block { position: fixed; inset: 0; z-index: 999; }
.tour-pop { position: fixed; z-index: 1001; width: 22rem; max-width: calc(100vw - 2rem); background: #fff; color: #000; border: 1px solid #000; padding: .8rem 1rem; font: 15px/1.45 system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; }
.tour-pop h2 { font-size: 1rem; margin: 0 0 .3rem; }
.tour-pop p { margin: 0 0 .7rem; }
.tour-pop .tour-nav { display: flex; align-items: center; gap: .4rem; }
.tour-pop .tour-n { color: #555; font-size: .8rem; margin-right: auto; }
.tour-pop button { font: inherit; font-size: .85rem; background: #fff; border: 1px solid #ccc; padding: .1rem .55rem; cursor: pointer; }
.tour-pop button.tour-next { background: #000; color: #fff; border-color: #000; }
button.tourbtn { font: inherit; font-size: .85rem; background: #fff; border: 1px solid #ccc; padding: .05rem .5rem; cursor: pointer; }
"""

JS = r"""
function isoTour(key, steps, auto) {
  const $ = s => s ? document.querySelector(s) : null;
  let i = 0, spot, pop, block;
  const seen = () => { try { return localStorage.getItem(key) === "1"; } catch (_) { return true; } };
  const mark = () => { try { localStorage.setItem(key, "1"); } catch (_) {} };
  function end() {
    mark();
    for (const n of [spot, pop, block]) n && n.remove();
    spot = pop = block = null;
    document.removeEventListener("keydown", keys, true);
    removeEventListener("resize", place);
  }
  function keys(ev) {
    if (ev.key === "Escape") end();
    else if (ev.key === "ArrowRight" || ev.key === "Enter") go(i + 1);
    else if (ev.key === "ArrowLeft") go(i - 1);
    else return;
    ev.preventDefault(); ev.stopPropagation();
  }
  function place() {
    if (!pop) return;
    const t = $(steps[i].sel), W = innerWidth, H = innerHeight, m = 12;
    if (!t) {
      spot.style.cssText = "left:50%;top:50%;width:0;height:0";
      pop.style.left = Math.max(16, (W - pop.offsetWidth) / 2) + "px";
      pop.style.top = Math.max(16, (H - pop.offsetHeight) / 2) + "px";
      return;
    }
    const r = t.getBoundingClientRect();
    const top = Math.max(4, r.top - 6), bottom = Math.min(H - 4, r.bottom + 6);
    Object.assign(spot.style, { left: (r.left - 6) + "px", top: top + "px", width: (r.width + 12) + "px", height: (bottom - top) + "px" });
    const ph = pop.offsetHeight, pw = pop.offsetWidth;
    let y;
    if (bottom + m + ph < H) y = bottom + m;
    else if (top - m - ph > 0) y = top - m - ph;
    else if (r.right + m + pw < W) { pop.style.left = (r.right + m) + "px"; pop.style.top = Math.max(16, Math.min(H - ph - 16, r.top)) + "px"; return; }
    else y = H - ph - 16;
    pop.style.top = y + "px";
    pop.style.left = Math.max(16, Math.min(W - pw - 16, r.left)) + "px";
  }
  function go(n) {
    const dir = n >= i ? 1 : -1;
    while (n >= 0 && n < steps.length && steps[n].sel && !$(steps[n].sel)) n += dir;
    if (n < 0) return;
    if (n >= steps.length) return end();
    i = n;
    const s = steps[i], t = $(s.sel);
    if (t) t.scrollIntoView({ block: "nearest" });
    pop.replaceChildren();
    const h = document.createElement("h2"); h.textContent = s.title;
    const p = document.createElement("p"); p.textContent = s.text;
    const nav = document.createElement("div"); nav.className = "tour-nav";
    const num = document.createElement("span"); num.className = "tour-n"; num.textContent = `${i + 1} of ${steps.length}`;
    const btn = (label, cls, f) => { const b = document.createElement("button"); b.textContent = label; b.className = cls; b.onclick = f; return b; };
    nav.append(num, btn("Skip", "", end));
    if (i > 0) nav.append(btn("Back", "", () => go(i - 1)));
    nav.append(btn(i === steps.length - 1 ? "Done" : "Next", "tour-next", () => go(i + 1)));
    pop.append(h, p, nav);
    pop.querySelector(".tour-next").focus();
    requestAnimationFrame(place);
  }
  function start() {
    if (pop) end();
    block = document.createElement("div"); block.className = "tour-block";
    spot = document.createElement("div"); spot.className = "tour-spot";
    pop = document.createElement("div"); pop.className = "tour-pop"; pop.setAttribute("role", "dialog"); pop.setAttribute("aria-label", "Page tour");
    document.body.append(block, spot, pop);
    document.addEventListener("keydown", keys, true);
    addEventListener("resize", place);
    go(0);
  }
  const b = document.getElementById("tourbtn");
  if (b) b.addEventListener("click", start);
  if (auto && !seen() && !/[?&]notour\b/.test(location.search)) setTimeout(start, 400);
}
"""


def inject(page: str, key: str, steps: list[dict]) -> str:
    """Add the tour CSS before </style> and the tour script before </body>."""
    if page.count("</style>") != 1 or page.count("</body>") != 1:
        raise SystemExit("tour.inject expects one </style> and one </body>")
    data = json.dumps(steps, ensure_ascii=False).replace("</", "<\\/")
    script = f"<script>\n{JS}\nisoTour({json.dumps(key)}, {data}, true);\n</script>\n"
    return page.replace("</style>", CSS + "</style>").replace("</body>", script + "</body>")

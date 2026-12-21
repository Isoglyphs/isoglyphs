"""Record the screenshots and short tutorial clips used in the README.

Drives the built pages in docs/ with Playwright and writes docs/media/:

  explorer.png, editor.png, learn.png, tour.png   screenshots, 1280 x 800
  explorer.gif/.mp4, editor.gif/.mp4, learn.gif/.mp4   short walkthroughs

GIFs play inline on GitHub; the MP4s are smaller and sharper for linking.
A fake pointer is drawn on the page because recordings don't show the real one.

Needs the `media` dependency group, a Chrome install (or `playwright install
chromium`) and ffmpeg:

  uv run --group media tools/record_media.py
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OUT = DOCS / "media"
SIZE = {"width": 1280, "height": 800}

POINTER = """
addEventListener("DOMContentLoaded", () => {
  const d = document.createElement("div");
  d.style.cssText = "position:fixed;z-index:99999;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;" +
    "background:rgba(6,69,173,.35);border:2px solid #0645ad;pointer-events:none;left:-40px;top:-40px;transition:transform .12s";
  document.body.append(d);
  addEventListener("mousemove", e => { d.style.left = e.clientX + "px"; d.style.top = e.clientY + "px"; }, true);
  addEventListener("mousedown", () => { d.style.transform = "scale(.6)"; }, true);
  addEventListener("mouseup", () => { d.style.transform = ""; }, true);
});
"""


def url(page: str, tour: bool = False) -> str:
    return (DOCS / page).as_uri() + ("" if tour else "?notour")


def click(p: Page, selector: str, pause: int = 500, **kw) -> None:
    box = p.locator(selector).first.bounding_box()
    assert box, f"not visible: {selector}"
    p.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, steps=18)
    p.wait_for_timeout(250)
    p.locator(selector).first.click(**kw)
    p.wait_for_timeout(pause)


def type_slowly(p: Page, text: str) -> None:
    p.keyboard.type(text, delay=70)


def explorer(p: Page) -> None:
    p.goto(url("index.html"))
    p.wait_for_timeout(900)
    click(p, '.node[aria-label^="feedback loop,"]', 1600)
    click(p, '.node[aria-label^="delay,"]', 1600)
    click(p, 'nav.tabs button[data-view="list"]', 900)
    click(p, "#q", 200)
    type_slowly(p, "loop")
    p.wait_for_timeout(1400)
    click(p, 'nav.tabs button[data-view="sources"]', 1600)


def editor(p: Page) -> None:
    p.goto(url("editor.html"))
    p.evaluate("localStorage.removeItem('isoglyphs-editor-draft')")
    p.reload()
    p.wait_for_timeout(700)
    click(p, "#ed", 300)
    type_slowly(p, "Prices rose, demand fell, and prices dropped again: a :feed")
    p.wait_for_timeout(700)
    p.keyboard.press("Shift+Enter")
    p.wait_for_timeout(500)
    type_slowly(p, ". The correction came months late :del")
    p.wait_for_timeout(700)
    p.keyboard.press("Shift+Enter")
    type_slowly(p, ". Later the ")
    click(p, '#palette button[aria-label="Insert feedback loop"]', 400)
    type_slowly(p, " turned again. Nobody could see inside the black box.")
    p.wait_for_timeout(900)
    click(p, '#sugs button:has-text("add")', 1200)
    click(p, "#copyhtml", 1500)


def learn(p: Page) -> None:
    p.goto(url("learn.html"))
    p.evaluate("localStorage.removeItem('isoglyphs-learn')")
    p.reload()
    p.wait_for_timeout(900)
    for n, wrong in enumerate((False, False, True, False)):
        target = p.evaluate("Q.id")
        ids = p.locator("#options button").evaluate_all("bs => bs.map(b => b.dataset.id)")
        k = next(i for i, x in enumerate(ids) if x != target) if wrong else ids.index(target)
        p.wait_for_timeout(700)
        click(p, f"#options button >> nth={k}", 2200 if wrong else 1100)
        click(p, "#result .next", 400)
        if n == 1:
            click(p, 'button[data-drill="find"]', 900)
    click(p, "#small", 1800)


def screenshots(browser) -> None:
    ctx = browser.new_context(viewport=SIZE)
    p = ctx.new_page()
    p.goto(url("index.html"))
    p.locator('.node[aria-label^="feedback loop,"]').click()
    p.wait_for_timeout(400)
    p.screenshot(path=OUT / "explorer.png")
    p.goto(url("editor.html"))
    p.on("dialog", lambda d: d.accept())
    p.click("#example")
    p.locator("#ed").click()
    p.keyboard.press("Meta+End")
    p.keyboard.type(" :feed")
    p.wait_for_timeout(300)
    p.screenshot(path=OUT / "editor.png")
    p.keyboard.press("Escape")
    p.goto(url("learn.html"))
    p.wait_for_timeout(300)
    p.screenshot(path=OUT / "learn.png")
    p.goto(url("index.html", tour=True))
    p.evaluate("localStorage.removeItem('isoglyphs-tour-explorer')")
    p.reload()
    p.wait_for_selector(".tour-pop")
    p.keyboard.press("ArrowRight")
    p.wait_for_timeout(600)
    p.screenshot(path=OUT / "tour.png")
    ctx.close()


def record(browser, name: str, script) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        ctx = browser.new_context(viewport=SIZE, record_video_dir=tmp, record_video_size=SIZE)
        ctx.add_init_script(POINTER)
        p = ctx.new_page()
        p.on("dialog", lambda d: d.accept())
        script(p)
        p.wait_for_timeout(600)
        video = Path(p.video.path())
        ctx.close()
        trim = ["-ss", "1.0"]  # skip the blank page before the first load
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *trim, "-i", video, "-vf", "fps=30,scale=1280:-2",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "26", "-movflags", "+faststart",
                        OUT / f"{name}.mp4"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *trim, "-i", video, "-vf",
                        "fps=10,scale=880:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];"
                        "[b][p]paletteuse=dither=none:diff_mode=rectangle",
                        OUT / f"{name}.gif"], check=True)


def main() -> int:
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is needed to encode the clips")
    for page in ("index.html", "editor.html", "learn.html"):
        if not (DOCS / page).exists():
            raise SystemExit(f"docs/{page} is missing; build the site first")
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel="chrome")
        except Exception:
            browser = pw.chromium.launch()
        screenshots(browser)
        for name, script in (("explorer", explorer), ("editor", editor), ("learn", learn)):
            record(browser, name, script)
        browser.close()
    for f in sorted(OUT.iterdir()):
        print(f"{f.relative_to(ROOT)}  {f.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

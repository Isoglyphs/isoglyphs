"""Measure how alike the dictionary glyphs look in a given font.

Each glyph is rasterised with FreeType (via Pillow) at 12 px and 48 px, placed
as it would sit in a line of text: on a shared baseline, centred on its advance
width. Every pair is then compared with

- IoU of the binarised bitmaps (ink >= 50%): overlap of the shapes, and
- SSIM of the greyscale bitmaps: structural similarity, which also sees
  anti-aliased detail that binarisation drops at 12 px.

Only pairs both covered by the font are compared; missing code points are
listed in the summary. "Groups" are the visual groups from the brief (circled,
squared, arrows), not the dictionary's semantic families.

Outputs (in reports/):
  confusability.csv          every pair, every font, every size
  confusability_summary.md   coverage + worst within-group pairs per font
  heatmap_<font>_<size>px.png

Usage:
  uv run tools/confusability.py --baseline              # pinned fallback fonts
  uv run tools/confusability.py --font dist/X.otf       # any font file(s)
  uv run tools/confusability.py --font dist/X.otf --threshold 0.6 --metric iou
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from skimage.metrics import structural_similarity

ROOT = Path(__file__).resolve().parent.parent
DICTIONARY = ROOT / "data" / "dictionary.json"
REPORTS = ROOT / "reports"
FALLBACK_DIR = ROOT / "fonts" / "fallback"

SIZES = (12, 48)
INK_THRESHOLD = 128

# Visual groups: glyphs that share a silhouette and must stay easy to tell apart.
GROUPS: dict[str, list[str]] = {
    "circled": [
        "complex-system", "fragile", "antifragile", "observer",
        "requisite-variety", "goal", "information", "control-lever",
    ],
    "squared": [
        "white-box-system", "black-box-system", "robust", "stock",
        "subsystem", "variety", "boundary", "constraint",
    ],
    "arrows": [
        "causal", "delay", "learning", "attenuation",
        "amplification", "homeostasis", "feedback-loop", "tipping-point",
    ],
}
GROUP_OF = {gid: g for g, ids in GROUPS.items() for gid in ids}

# Heatmap: sequential blue ramp, light (near 0) -> dark (near 1).
RAMP = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
MISSING_COLOR = "#e4e3df"


@dataclass
class Entry:
    id: str
    glyph: str
    term: str

    @property
    def group(self) -> str:
        return GROUP_OF.get(self.id, "other")


def load_entries() -> list[Entry]:
    data = json.loads(DICTIONARY.read_text(encoding="utf-8"))
    entries = [Entry(e["id"], e["glyph"], e["term"]) for e in data["entries"]]
    order = {gid: i for i, gid in enumerate(itertools.chain(*GROUPS.values()))}
    return sorted(entries, key=lambda e: (order.get(e.id, len(order)), e.id))


def font_label(path: Path) -> str:
    return path.stem


def rasterise(font_path: Path, glyph: str, size: int) -> np.ndarray:
    """Greyscale ink image (0 = paper, 255 = ink) on a fixed canvas per size."""
    font = ImageFont.truetype(str(font_path), size, layout_engine=ImageFont.Layout.BASIC)
    w, h = 2 * size, math.ceil(1.6 * size)
    img = Image.new("L", (w, h), 0)
    ImageDraw.Draw(img).text((w / 2, round(1.15 * size)), glyph, fill=255, font=font, anchor="ms")
    return np.asarray(img)


def iou(a: np.ndarray, b: np.ndarray) -> float:
    ba, bb = a >= INK_THRESHOLD, b >= INK_THRESHOLD
    union = np.logical_or(ba, bb).sum()
    return float(np.logical_and(ba, bb).sum() / union) if union else float("nan")


def ssim(a: np.ndarray, b: np.ndarray) -> float:
    win = min(7, *a.shape) | 1
    return float(structural_similarity(a, b, data_range=255, win_size=win))


def measure(font_path: Path, entries: list[Entry]) -> tuple[list[dict], list[Entry]]:
    cmap = TTFont(font_path).getBestCmap()
    covered = [e for e in entries if ord(e.glyph) in cmap]
    missing = [e for e in entries if ord(e.glyph) not in cmap]
    rows = []
    for size in SIZES:
        bitmaps = {e.id: rasterise(font_path, e.glyph, size) for e in covered}
        for a, b in itertools.combinations(covered, 2):
            rows.append({
                "font": font_label(font_path),
                "size_px": size,
                "a": a.id,
                "b": b.id,
                "glyph_a": a.glyph,
                "glyph_b": b.glyph,
                "group_a": a.group,
                "group_b": b.group,
                "same_group": a.group == b.group and a.group != "other",
                "iou": round(iou(bitmaps[a.id], bitmaps[b.id]), 4),
                "ssim": round(ssim(bitmaps[a.id], bitmaps[b.id]), 4),
            })
    return rows, missing


def heatmap(font_path: Path, entries: list[Entry], rows: list[dict], size: int, metric: str) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.font_manager import FontProperties

    n = len(entries)
    idx = {e.id: i for i, e in enumerate(entries)}
    m = np.full((n, n), np.nan)
    for r in rows:
        if r["size_px"] == size:
            i, j = sorted((idx[r["a"]], idx[r["b"]]))
            m[j, i] = r[metric]
    mask_upper = np.triu(np.ones((n, n), dtype=bool))
    covered = {r["a"] for r in rows} | {r["b"] for r in rows}

    cmap = LinearSegmentedColormap.from_list("seq", RAMP)
    cmap.set_bad((0, 0, 0, 0))
    shown = np.ma.masked_where(mask_upper | np.isnan(m), m)

    fig, ax = plt.subplots(figsize=(11, 10), dpi=150)
    ax.imshow(np.where(mask_upper, np.nan, 0), cmap=LinearSegmentedColormap.from_list("w", ["#ffffff"] * 2))
    im = ax.imshow(shown, cmap=cmap, vmin=0, vmax=1, interpolation="nearest")

    # Grey out rows/columns for glyphs the font does not cover.
    for e in entries:
        if e.id not in covered:
            k = idx[e.id]
            ax.add_patch(plt.Rectangle((-0.5, k - 0.5), k, 1, color=MISSING_COLOR, lw=0))
            ax.add_patch(plt.Rectangle((k - 0.5, k + 0.5), 1, n - k - 1, color=MISSING_COLOR, lw=0))

    # Outline each within-group triangle.
    start = 0
    for ids in GROUPS.values():
        k = len(ids)
        xs = [start - 0.5, start - 0.5, start + k - 0.5, start - 0.5]
        ys = [start - 0.5, start + k - 0.5, start + k - 0.5, start - 0.5]
        ax.plot(xs, ys, color="#1f1f1d", lw=1.2)
        start += k

    label_font = FontProperties(fname=str(FALLBACK_DIR / "STIXTwoMath-Regular.otf"), size=8)
    labels = [f"{e.glyph}  {e.id}" for e in entries]
    ax.set_xticks(range(n), labels, rotation=90, fontproperties=label_font)
    ax.set_yticks(range(n), labels, fontproperties=label_font)
    ax.tick_params(length=0, colors="#4a4a46")
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title(
        f"Glyph similarity ({metric.upper()}) in {font_label(font_path)} at {size} px\n"
        "Darker = more alike. Outlined: circled, squared and arrow groups. Grey: glyph missing from font.",
        loc="left", fontsize=10, color="#1f1f1d",
    )
    cbar = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cbar.outline.set_visible(False)
    cbar.ax.tick_params(labelsize=8, colors="#4a4a46")
    fig.tight_layout()
    out = REPORTS / f"heatmap_{font_label(font_path)}_{size}px_{metric}.png"
    fig.savefig(out, facecolor="white")
    plt.close(fig)
    return out


def summarise(results: dict[Path, tuple[list[dict], list[Entry]]], top: int) -> str:
    lines = [
        "# Confusability summary",
        "",
        "Generated by `tools/confusability.py`. IoU on binarised bitmaps, SSIM on greyscale;",
        "glyphs placed on a shared baseline, centred on their advance. 1.0 = identical.",
        "",
        "## Coverage",
        "",
        "| Font | Covered | Missing |",
        "|---|---|---|",
    ]
    total = len(load_entries())
    for path, (_, missing) in results.items():
        miss = ", ".join(f"{e.glyph} {e.id}" for e in missing) or "none"
        lines.append(f"| {font_label(path)} | {total - len(missing)}/{total} | {miss} |")
    lines.append("")

    lines += [
        "## Within-group similarity",
        "",
        "Max and mean over all covered pairs inside each visual group.",
        "",
        "| Font | Size | Group | Pairs | Max IoU | Mean IoU | Max SSIM | Mean SSIM |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for path, (rows, _) in results.items():
        for size in SIZES:
            for g in GROUPS:
                sel = [r for r in rows if r["size_px"] == size and r["same_group"] and r["group_a"] == g]
                if not sel:
                    continue
                ious = [r["iou"] for r in sel]
                ssims = [r["ssim"] for r in sel]
                lines.append(
                    f"| {font_label(path)} | {size} | {g} | {len(sel)} | {max(ious):.3f} | "
                    f"{np.mean(ious):.3f} | {max(ssims):.3f} | {np.mean(ssims):.3f} |"
                )
    lines.append("")

    for path, (rows, _) in results.items():
        lines += [
            f"## Most similar within-group pairs: {font_label(path)} at 12 px",
            "",
            "| Pair | Group | IoU | SSIM |",
            "|---|---|---|---|",
        ]
        sel = sorted(
            (r for r in rows if r["size_px"] == 12 and r["same_group"]),
            key=lambda r: r["iou"], reverse=True,
        )[:top]
        for r in sel:
            lines.append(
                f"| {r['glyph_a']} {r['a']} / {r['glyph_b']} {r['b']} | {r['group_a']} | {r['iou']:.3f} | {r['ssim']:.3f} |"
            )
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--font", type=Path, action="append", default=[], help="font file to measure (repeatable)")
    parser.add_argument("--baseline", action="store_true", help="measure the pinned fallback fonts")
    parser.add_argument("--threshold", type=float, help="fail if any within-group pair in a --font exceeds this")
    parser.add_argument("--metric", choices=("iou", "ssim"), default="iou", help="metric for --threshold and heatmaps")
    parser.add_argument("--top", type=int, default=10, help="pairs to list per font in the summary")
    args = parser.parse_args()

    fonts = list(args.font)
    if args.baseline:
        if not FALLBACK_DIR.exists():
            parser.error("fonts/fallback/ missing; run tools/fetch_fonts.py first")
        fonts += sorted(FALLBACK_DIR.glob("*.[ot]tf"))
    if not fonts:
        parser.error("pass --font and/or --baseline")

    entries = load_entries()
    REPORTS.mkdir(exist_ok=True)
    results = {}
    for path in fonts:
        rows, missing = measure(path, entries)
        results[path] = (rows, missing)
        for size in SIZES:
            heatmap(path, entries, rows, size, args.metric)
        print(f"{font_label(path)}: {len(entries) - len(missing)}/{len(entries)} glyphs, {len(rows)} pair measurements")

    all_rows = [r for rows, _ in results.values() for r in rows]
    with (REPORTS / "confusability.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    (REPORTS / "confusability_summary.md").write_text(summarise(results, args.top), encoding="utf-8")
    print(f"Wrote {REPORTS.relative_to(ROOT)}/confusability.csv, confusability_summary.md and heatmaps")

    if args.threshold is not None:
        # Only fonts passed with --font are held to the threshold; fallbacks are the baseline.
        checked = {font_label(f) for f in args.font}
        failures = [
            r for r in all_rows
            if r["font"] in checked and r["same_group"] and r[args.metric] > args.threshold
        ]
        for r in failures:
            print(
                f"FAIL {r['font']} {r['size_px']}px: {r['glyph_a']} {r['a']} / {r['glyph_b']} {r['b']} "
                f"{args.metric}={r[args.metric]:.3f} > {args.threshold}",
                file=sys.stderr,
            )
        if failures:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

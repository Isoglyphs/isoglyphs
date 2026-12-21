"""Download the pinned third-party fonts the build uses.

- fonts/fallback/: fallback fonts for the confusability baseline, so the
  "before" numbers quoted in the paper can be reproduced exactly.
- fonts/reference/: STIX Two Text, the body face the glyphs are drawn
  against, used to typeset the PDF specimen.

Both are git-ignored and verified by SHA-256.

Usage: uv run tools/fetch_fonts.py
"""

from __future__ import annotations

import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FALLBACK_DIR = ROOT / "fonts" / "fallback"
REFERENCE_DIR = ROOT / "fonts" / "reference"

# name -> (url, path inside zip or None, sha256 of the font file)
FALLBACK_FONTS: dict[str, tuple[str, str | None, str]] = {
    "STIXTwoMath-Regular.otf": (
        "https://raw.githubusercontent.com/stipub/stixfonts/37308d44583ef882dc8b544aaa2e80ac8c406ebf/fonts/static_otf/STIXTwoMath-Regular.otf",
        None,
        "f2076b9f1676438439dd41e23676f5ab99056e83d6b8f8c27841591ef2ccfa72",
    ),
    "NotoSansMath-Regular.ttf": (
        "https://raw.githubusercontent.com/google/fonts/dbd1ab6e65dc59bcda3ca8de9fd372f58f98e0af/ofl/notosansmath/NotoSansMath-Regular.ttf",
        None,
        "3f495fe933c06786e4d5f6d86b8ee70b6753a68ee3b9d87528726de0f6e2c47d",
    ),
    "DejaVuSans.ttf": (
        "https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip",
        "dejavu-fonts-ttf-2.37/ttf/DejaVuSans.ttf",
        "7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954",
    ),
}

REFERENCE_FONTS: dict[str, tuple[str, str | None, str]] = {
    "STIXTwoText-Regular.otf": (
        "https://raw.githubusercontent.com/stipub/stixfonts/37308d44583ef882dc8b544aaa2e80ac8c406ebf/fonts/static_otf/STIXTwoText-Regular.otf",
        None,
        "ab52d1c4b2f61578692e52543eb090ffa65a1ecae61140e3da069d838256e1af",
    ),
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fetch(directory: Path, name: str, url: str, member: str | None, expected: str) -> Path:
    target = directory / name
    if target.exists() and sha256(target.read_bytes()) == expected:
        return target
    with urllib.request.urlopen(url) as resp:
        data = resp.read()
    if member:
        data = zipfile.ZipFile(io.BytesIO(data)).read(member)
    actual = sha256(data)
    if actual != expected:
        raise SystemExit(f"{name}: SHA-256 mismatch\n  expected {expected}\n  got      {actual}")
    target.write_bytes(data)
    return target


def main() -> int:
    for directory, fonts in ((FALLBACK_DIR, FALLBACK_FONTS), (REFERENCE_DIR, REFERENCE_FONTS)):
        directory.mkdir(parents=True, exist_ok=True)
        for name, (url, member, expected) in fonts.items():
            path = fetch(directory, name, url, member, expected)
            print(f"{name}: OK ({path.relative_to(ROOT)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

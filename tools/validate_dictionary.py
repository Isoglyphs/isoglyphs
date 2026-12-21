"""Validate data/dictionary.json and report relation asymmetries.

Schema errors (missing fields, bad code points, PUA, duplicates, unknown ids)
always fail. Relation asymmetries are the author's content, so they are only
reported, in reports/relations.md; pass --strict to fail on them too.

Usage: uv run tools/validate_dictionary.py [--strict]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DICTIONARY = ROOT / "data" / "dictionary.json"
REPORT = ROOT / "reports" / "relations.md"

ROOT_ID = "complex-system"
FAMILIES = {
    "root",
    "structural part",
    "distinctions",
    "epistemic stances",
    "structures and dynamics",
    "response stances",
    "architectural elements",
    "organisational forms",
    "atomic relations",
}
REQUIRED = {
    "id": str,
    "glyph": str,
    "codepoint": str,
    "unicode_name": str,
    "term": str,
    "definition": str,
    "family": str,
    "connected_to": dict,
}
RELATIONS = ("larger", "siblings", "smaller")
RATIONALE_STATUSES = {"draft", "approved"}
PUA_RANGES = ((0xE000, 0xF8FF), (0xF0000, 0xFFFFD), (0x100000, 0x10FFFD))
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
CODEPOINT = re.compile(r"^U\+[0-9A-F]{4,6}$")


def is_pua(cp: int) -> bool:
    return any(lo <= cp <= hi for lo, hi in PUA_RANGES)


def check_schema(entries: list[dict]) -> list[str]:
    errors: list[str] = []
    seen: dict[str, dict[str, str]] = {"id": {}, "glyph": {}, "codepoint": {}}

    for i, e in enumerate(entries):
        label = e.get("id", f"entry #{i}")
        for field, typ in REQUIRED.items():
            if field not in e:
                errors.append(f"{label}: missing field '{field}'")
            elif not isinstance(e[field], typ):
                errors.append(f"{label}: '{field}' should be {typ.__name__}")
        if any(f not in e for f in REQUIRED):
            continue

        if not SLUG.match(e["id"]):
            errors.append(f"{label}: id is not a kebab-case slug")
        if e["family"] not in FAMILIES:
            errors.append(f"{label}: unknown family '{e['family']}'")
        if not e["definition"].strip() or not e["term"].strip():
            errors.append(f"{label}: empty term or definition")
        if "rationale" in e and (not isinstance(e["rationale"], str) or not e["rationale"].strip()):
            errors.append(f"{label}: rationale must be a non-empty string")
        if e.get("rationale_status", "draft") not in RATIONALE_STATUSES:
            errors.append(f"{label}: rationale_status must be one of {sorted(RATIONALE_STATUSES)}")

        if len(e["glyph"]) != 1:
            errors.append(f"{label}: glyph must be a single code point, got {e['glyph']!r}")
        elif not CODEPOINT.match(e["codepoint"]):
            errors.append(f"{label}: codepoint {e['codepoint']!r} is not of the form U+XXXX")
        else:
            cp = ord(e["glyph"])
            if f"U+{cp:04X}" != e["codepoint"]:
                errors.append(f"{label}: glyph is U+{cp:04X} but codepoint says {e['codepoint']}")
            if is_pua(cp):
                errors.append(f"{label}: {e['codepoint']} is in a Private Use Area")
            name = unicodedata.name(e["glyph"], None)
            if name is None:
                errors.append(f"{label}: {e['codepoint']} is unassigned in Unicode {unicodedata.unidata_version}")
            elif name != e["unicode_name"]:
                errors.append(f"{label}: unicode_name {e['unicode_name']!r} != {name!r}")

        for key in seen:
            other = seen[key].get(e[key])
            if other:
                errors.append(f"{label}: duplicate {key} {e[key]!r} (also used by {other})")
            seen[key][e[key]] = label

        rel = e["connected_to"]
        for r in RELATIONS:
            if r not in rel or not isinstance(rel[r], list):
                errors.append(f"{label}: connected_to.{r} missing or not a list")
        extra = set(rel) - set(RELATIONS)
        if extra:
            errors.append(f"{label}: unexpected connected_to keys {sorted(extra)}")

    ids = set(seen["id"])
    for e in entries:
        for r in RELATIONS:
            for target in e.get("connected_to", {}).get(r, []):
                if target not in ids:
                    errors.append(f"{e['id']}: connected_to.{r} references unknown id '{target}'")
                if target == e["id"]:
                    errors.append(f"{e['id']}: connected_to.{r} references itself")
            dupes = {t for t in e.get("connected_to", {}).get(r, []) if e["connected_to"][r].count(t) > 1}
            if dupes:
                errors.append(f"{e['id']}: connected_to.{r} lists {sorted(dupes)} more than once")

    roots = [e["id"] for e in entries if e.get("family") == "root"]
    if roots != [ROOT_ID]:
        errors.append(f"expected exactly one root '{ROOT_ID}', found {roots}")
    return errors


def check_relations(entries: list[dict]) -> dict[str, list[str]]:
    """Return asymmetries grouped by rule. Assumes the schema check passed."""
    rel = {e["id"]: e["connected_to"] for e in entries}
    issues: dict[str, list[str]] = {
        "Non-root entries missing ⊕ complex-system in `larger`": [],
        "Sibling relations that are not mutual": [],
        "`larger` without the matching `smaller` on the other entry": [],
        "`smaller` without the matching `larger` on the other entry": [],
        "Same pair listed under two relation types": [],
    }
    keys = list(issues)

    for a, r in rel.items():
        if a != ROOT_ID and ROOT_ID not in r["larger"]:
            issues[keys[0]].append(f"`{a}`")
        for b in r["siblings"]:
            if b in rel and a not in rel[b]["siblings"]:
                issues[keys[1]].append(f"`{a}` lists `{b}` as sibling, but `{b}` does not list `{a}`")
        for b in r["larger"]:
            if b in rel and a not in rel[b]["smaller"]:
                issues[keys[2]].append(f"`{a}` lists `{b}` as larger, but `{b}` does not list `{a}` as smaller")
        for b in r["smaller"]:
            if b in rel and a not in rel[b]["larger"]:
                issues[keys[3]].append(f"`{a}` lists `{b}` as smaller, but `{b}` does not list `{a}` as larger")
        for x, y in (("larger", "siblings"), ("larger", "smaller"), ("siblings", "smaller")):
            for b in sorted(set(r[x]) & set(r[y])):
                issues[keys[4]].append(f"`{a}` lists `{b}` as both {x} and {y}")
    return issues


def write_report(issues: dict[str, list[str]], version: str) -> int:
    total = sum(len(v) for v in issues.values())
    lines = [
        "# Relation asymmetry report",
        "",
        f"Generated by `tools/validate_dictionary.py` from `data/dictionary.json` ({version}).",
        "These are reported, not fixed: the relations are the author's content.",
        "",
        f"**{total} issue(s).**",
        "",
    ]
    for heading, items in issues.items():
        lines.append(f"## {heading} ({len(items)})")
        lines.append("")
        lines.extend(f"- {item}" for item in items) if items else lines.append("None.")
        lines.append("")
    REPORT.parent.mkdir(exist_ok=True)
    REPORT.write_text("\n".join(lines))
    return total


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--strict", action="store_true", help="fail on relation asymmetries")
    args = parser.parse_args()

    data = json.loads(DICTIONARY.read_text(encoding="utf-8"))
    entries = data.get("entries", [])

    errors = check_schema(entries)
    if errors:
        print(f"Schema: {len(errors)} error(s)", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(f"Schema: OK ({len(entries)} entries)")

    issues = check_relations(entries)
    total = write_report(issues, data.get("version", "unversioned"))
    print(f"Relations: {total} asymmetry issue(s), see {REPORT.relative_to(ROOT)}")
    for heading, items in issues.items():
        if items:
            print(f"  {heading}: {len(items)}")
    return 1 if args.strict and total else 0


if __name__ == "__main__":
    sys.exit(main())

import json
from pathlib import Path
import re
import runpy
import zipfile

import pytest


ROOT = Path(__file__).resolve().parents[1]


def test_built_explorer_covers_dictionary():
    dictionary = json.loads((ROOT / "data/dictionary.json").read_text(encoding="utf-8"))
    html = (ROOT / "docs/index.html").read_text(encoding="utf-8")
    embedded = re.search(r'<script id="data" type="application/json">(.*?)</script>', html)
    assert embedded is not None
    payload = json.loads(embedded[1])

    assert [entry["id"] for entry in payload["entries"]] == [
        entry["id"] for entry in dictionary["entries"]
    ]
    assert "guided_path" not in payload
    assert not any(k in entry for entry in payload["entries"] for k in ("larger", "siblings", "smaller"))
    source_keys = {source["key"] for source in payload["sources"]}
    assert source_keys == {
        source["bibkey"] for entry in dictionary["entries"] for source in entry["sources"]
    }
    assert (ROOT / "docs/fonts/Isoglyphs-Regular.woff2").read_bytes() == (
        ROOT / "dist/Isoglyphs-Regular.woff2"
    ).read_bytes()


def test_unknown_source_names_affected_entry(monkeypatch, tmp_path):
    payload = runpy.run_path(str(ROOT / "build/build_site.py"))["payload"]
    monkeypatch.setitem(payload.__globals__, "ROOT", tmp_path)
    data = tmp_path / "data"
    data.mkdir()
    (data / "dictionary.json").write_text(json.dumps({
        "entries": [{"id": "complex-system", "sources": [{"bibkey": "missing"}]}],
    }), encoding="utf-8")
    (data / "sources.bib").write_text("", encoding="utf-8")

    with pytest.raises(SystemExit, match="complex-system: unknown source citation key 'missing'"):
        payload()


def test_built_editor_covers_dictionary():
    dictionary = json.loads((ROOT / "data/dictionary.json").read_text(encoding="utf-8"))
    html = (ROOT / "docs/editor.html").read_text(encoding="utf-8")
    embedded = re.search(r'<script id="data" type="application/json">(.*?)</script>', html)
    assert embedded is not None
    payload = json.loads(embedded[1])

    assert [(e["id"], e["glyph"], e["term"]) for e in payload["entries"]] == [
        (e["id"], e["glyph"], e["term"]) for e in dictionary["entries"]
    ]
    unicode_range = re.search(r"unicode-range: ([^;]+);", html)[1].split(", ")
    assert sorted(unicode_range) == sorted(e["codepoint"] for e in dictionary["entries"])
    assert 'href="editor.html"' in (ROOT / "docs/index.html").read_text(encoding="utf-8")


def test_built_learning_page_covers_dictionary():
    dictionary = json.loads((ROOT / "data/dictionary.json").read_text(encoding="utf-8"))
    html = (ROOT / "docs/learn.html").read_text(encoding="utf-8")
    payload = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html)[1])

    assert [(e["id"], e["glyph"]) for e in payload["entries"]] == [
        (e["id"], e["glyph"]) for e in dictionary["entries"]
    ]
    ids = {e["id"] for e in dictionary["entries"]}
    assert all(set(members) <= ids for members in payload["groups"].values())
    for page in ("index.html", "editor.html"):
        assert 'href="learn.html"' in (ROOT / "docs" / page).read_text(encoding="utf-8")


def test_preprint_is_cited_everywhere():
    for path in ("docs/index.html", "docs/editor.html", "docs/learn.html", "docs/agent.html", "README.md", "CITATION.cff"):
        assert "10.5281/zenodo.24978652" in (ROOT / path).read_text(encoding="utf-8"), path


def test_published_skill_is_self_contained():
    with zipfile.ZipFile(ROOT / "docs/skill/isoglyphs-gloss.zip") as z:
        skill = z.read("isoglyphs-gloss/SKILL.md").decode("utf-8")
        assert z.read("isoglyphs-gloss/data/dictionary.json") == (ROOT / "data/dictionary.json").read_bytes()
        names = {n.removeprefix("isoglyphs-gloss/") for n in z.namelist()}
        build = runpy.run_path(str(ROOT / "build/build_skill.py"))
        for path in build["BUNDLE"]:
            assert z.read(f"isoglyphs-gloss/{path}") == (ROOT / path).read_bytes(), path
        assert skill == build["published_skill"]()
    assert "../" not in skill and "<repo>" not in skill
    assert {"TEACHING.md", "dist/Isoglyphs-Regular.otf", "integrations/isoglyphs.css"} <= names
    assert (ROOT / "docs/skill/SKILL.md").read_text(encoding="utf-8").startswith(skill)
    for page in ("index.html", "editor.html", "learn.html"):
        assert 'href="agent.html"' in (ROOT / "docs" / page).read_text(encoding="utf-8")

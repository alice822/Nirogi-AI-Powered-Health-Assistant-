"""Look up a plain-language 'what is this test' line. No language model."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

GLOSSARY_PATH = Path(__file__).resolve().parents[2] / "data" / "glossary" / "tests.json"


def _key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


@lru_cache(maxsize=1)
def _index() -> dict[str, str]:
    data = json.loads(GLOSSARY_PATH.read_text(encoding="utf-8"))
    index: dict[str, str] = {}
    for entry in data["tests"]:
        for name in entry["names"]:
            index[_key(name)] = entry["what"]
    return index


def explain(test_name: str) -> str | None:
    """Return what the test measures, or None if it is not in the glossary."""
    return _index().get(_key(test_name))


@lru_cache(maxsize=1)
def _entries() -> list[dict]:
    return json.loads(GLOSSARY_PATH.read_text(encoding="utf-8"))["tests"]


def find_tests(text: str) -> list[dict]:
    """Find glossary tests named in free text, e.g. 'what is my HbA1c?'.

    Matches whole words, case-insensitively, against every alias. Returns each
    entry once: {"name": first alias, "names": [...], "what": "..."}.
    """
    found = []
    lowered = text.lower()
    for entry in _entries():
        for alias in sorted(entry["names"], key=len, reverse=True):
            pattern = r"(?<![a-z0-9])" + re.escape(alias.lower()) + r"(?![a-z0-9])"
            if re.search(pattern, lowered):
                found.append({"name": entry["names"][0], "names": entry["names"], "what": entry["what"]})
                break
    return found

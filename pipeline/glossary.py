"""Look up a plain-language 'what is this test' line. No language model."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

GLOSSARY_PATH = Path(__file__).resolve().parent.parent / "glossary" / "tests.json"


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

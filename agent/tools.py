"""Tools the agent can use. Each is plain, testable code with no model involved."""
from __future__ import annotations

import re

from pipeline.glossary import find_tests

STATUS_WORDS = {
    "low": "below the range your lab printed",
    "high": "above the range your lab printed",
    "in_range": "inside the range your lab printed",
    "unknown": "not comparable, because no range was printed for it",
}


def _key(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def is_outside(r: dict) -> bool:
    return r.get("status") in ("low", "high")


def find_results(report: dict, text: str) -> list[dict]:
    """Results from the report that the message is about.

    Matches by glossary aliases ('Hb', 'SGPT') and by words of the printed name
    ('glucose' finds 'Glucose (Fasting)').
    """
    results = report.get("results", [])
    wanted_keys = {_key(n) for t in find_tests(text) for n in t["names"]}
    words = set(re.findall(r"[a-z0-9]+", text.lower()))
    out = []
    for r in results:
        name_words = [w for w in re.findall(r"[a-z0-9]+", r["name"].lower()) if len(w) > 2]
        if _key(r["name"]) in wanted_keys or (name_words and name_words[0] in words):
            out.append(r)
    return out


def describe_result(r: dict) -> str:
    rng = f" (lab range {r['ref_text']})" if r.get("ref_text") else ""
    lines = [f"**{r['name']}: {r['value']:g} {r['unit']}**{rng}. This is {STATUS_WORDS[r['status']]}."]
    if r.get("about"):
        lines.append(r["about"])
    if is_outside(r):
        lines.append("Being outside the range is not a diagnosis. It's worth asking your doctor about.")
    return "\n\n".join(lines)


def summarize(report: dict) -> str:
    results = report.get("results", [])
    n = len(results)
    out = [r for r in results if is_outside(r)]
    if n == 0:
        return "I couldn't find any results I can read safely in this report, so I haven't guessed anything."
    head = f"I read **{n} {'result' if n == 1 else 'results'}** from *{report.get('filename', 'your report')}*."
    if not out:
        return head + " All of them are inside the range your lab printed."
    lines = [head + f" **{len(out)}** {'is' if len(out) == 1 else 'are'} outside the range your lab printed:"]
    lines.append("\n".join(f"- {r['name']}: {r['value']:g} {r['unit']} ({'below' if r['status'] == 'low' else 'above'} range)" for r in out))
    lines.append("That is not a diagnosis. These are good things to talk about with your doctor.")
    return "\n\n".join(lines)


def doctor_questions(report: dict) -> list[str]:
    out = [r for r in report.get("results", []) if is_outside(r)][:3]
    qs = [f"Why might my {r['name']} be {'below' if r['status'] == 'low' else 'above'} the lab's range?" for r in out]
    return qs + ["Do I need any follow-up tests?", "Is there anything I should change in what I eat or do?"]


def glossary_answer(text: str) -> list[dict]:
    return find_tests(text)

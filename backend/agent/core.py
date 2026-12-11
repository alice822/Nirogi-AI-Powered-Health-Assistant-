"""The agent's planner: decide what the user wants, call the right tools, reply.

This version is rule-based (no language model). It returns the same shape a
model-based planner will, so the API and the chat screen will not change when
a model is added.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from . import safety, tools


@dataclass
class Reply:
    text: str
    kind: str = "text"  # "text" | "emergency" | "medication" | "diagnosis"
    sources: list[str] = field(default_factory=list)  # report lines the answer used


GREETING = re.compile(r"^\s*(hi|hello|hey|namaste|good (morning|afternoon|evening))\b", re.I)
HELP = re.compile(r"what can you do|how do(es)? (this|you|it) work|\bhelp\b", re.I)
SUMMARY = re.compile(r"explain|summar|overview|what does (my|the|this) report|my results|report say|go through|walk me", re.I)
QUESTIONS = re.compile(r"question|ask (my|the) doctor|tell my doctor", re.I)
OUTSIDE = re.compile(r"\b(high|low|abnormal|outside|out of range|flag(ged)?|bad|worr(y|ied))\b", re.I)

NO_REPORT = (
    "I don't have a report in this chat yet. Attach your lab report with the **paperclip** button and I'll "
    "explain each result."
)
CAPABILITIES = (
    "I can help you understand your lab reports:\n\n"
    "- Attach a report PDF and I'll explain each result in plain words\n"
    "- Ask about any test, like *What is hemoglobin?*\n"
    "- Ask *Which results are outside the range?*\n"
    "- Ask *What should I ask my doctor?*\n\n"
    "I don't diagnose, and I never advise on medicines."
)


def describe_report(report: dict) -> str:
    """What the agent says right after a report is attached."""
    if report.get("needs_ocr"):
        return (
            "I can't read photos or scans yet, so I haven't guessed anything from this file. Please attach the "
            "PDF version of your report, or ask your lab for one."
        )
    text = tools.summarize(report)
    if report.get("needs_review"):
        text += "\n\nThere were also some lines I couldn't read safely. Please check those with your lab."
    if report.get("results"):
        text += "\n\nAsk me about any result, for example *What is " + report["results"][0]["name"] + "?*"
    return text


def respond(message: str, report: dict | None) -> Reply:
    """Answer one user message, given the latest report in the conversation (if any)."""
    hit = safety.check(message)
    if hit:
        return Reply(hit.text, kind=hit.kind)

    if GREETING.match(message) and len(message.split()) <= 4:
        intro = "Hello! I'm Nirogi. I explain lab reports in plain language."
        return Reply(intro + ("" if report else " Attach a report with the paperclip to get started."))

    has_report = bool(report and report.get("results"))

    # A specific test, by name.
    if has_report:
        matched = tools.find_results(report, message)
        if matched:
            parts = [tools.describe_result(r) for r in matched[:3]]
            return Reply("\n\n---\n\n".join(parts), sources=[r["source"]["text"] for r in matched[:3] if r.get("source")])

    general = tools.glossary_answer(message)
    if general:
        parts = [f"**{t['name']}**: {t['what']}" for t in general[:3]]
        note = (
            "This test isn't in the report in this chat." if has_report
            else "If you attach your report, I can tell you your own result and how it compares with your lab's range."
        )
        return Reply("\n\n".join(parts) + "\n\n" + note)

    if QUESTIONS.search(message):
        if not has_report:
            return Reply(NO_REPORT)
        qs = "\n".join(f"- {q}" for q in tools.doctor_questions(report))
        return Reply("Here are some questions you could ask your doctor:\n\n" + qs)

    if OUTSIDE.search(message) or SUMMARY.search(message):
        if not has_report:
            return Reply(NO_REPORT)
        return Reply(tools.summarize(report))

    if HELP.search(message):
        return Reply(CAPABILITIES)

    return Reply(
        "I'm not sure how to help with that yet. Right now I can only answer questions about your lab report and "
        "what common tests measure.\n\n" + CAPABILITIES
    )

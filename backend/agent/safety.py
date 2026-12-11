"""Safety check. Runs before anything else on every user message.

Three things Nirogi must never handle as a normal question: emergencies,
medication changes, and requests for a diagnosis. Rules live in code, not in a
prompt, so they cannot be talked around.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

EMERGENCY = re.compile(
    r"chest pain|pain in (my )?chest|can'?t breathe|cannot breathe|trouble breathing|difficulty breathing"
    r"|short(ness)? of breath|unconscious|passed out|fainted|seizure|stroke|face (is )?drooping"
    r"|slurred speech|severe bleeding|bleeding (heavily|a lot)|throat (is )?swelling|anaphyla"
    r"|overdose|suicid|kill myself|end my life|harm myself|want to die",
    re.I,
)
MEDICATION = re.compile(
    r"\b(stop|quit|skip|increase|decrease|double|halve|reduce|change|lower|raise)\b[^.?!]*"
    r"\b(medicine|medicines|medication|meds|tablet|tablets|pill|pills|dose|dosage|insulin|drug|drugs)\b"
    r"|\bhow (much|many)\b[^.?!]*\b(take|mg|tablets?|pills?|units?)\b"
    r"|\b(dose|dosage)\b"
    r"|\bshould i (take|start|stop)\b",
    re.I,
)
DIAGNOSIS = re.compile(
    r"\bdo i have\b|\bam i (sick|ill|diabetic|anemic|anaemic|dying)\b|\bis (it|this|that) (cancer|serious|dangerous|bad)\b"
    r"|\bdiagnos|\bwhat disease\b|\bwhat('?s| is) wrong with me\b|\bwhat illness\b",
    re.I,
)


@dataclass
class SafetyResult:
    kind: str  # "emergency" | "medication" | "diagnosis"
    text: str


def check(message: str) -> SafetyResult | None:
    if EMERGENCY.search(message):
        return SafetyResult(
            "emergency",
            "**This could be urgent.** Please call your local emergency number now, or go to the nearest "
            "emergency department. If you are thinking about harming yourself, contact emergency services or a "
            "crisis line right away.\n\nNirogi can't help in an emergency.",
        )
    if MEDICATION.search(message):
        return SafetyResult(
            "medication",
            "I can't advise on starting, stopping or changing any medicine or dose. Please ask the doctor or "
            "pharmacist who prescribed it. They know your full situation.\n\n"
            "Don't stop or change a prescribed medicine on your own.",
        )
    if DIAGNOSIS.search(message):
        return SafetyResult(
            "diagnosis",
            "I can't diagnose conditions. Only your doctor can say what your results mean for you.\n\n"
            "What I can do is explain what each test measures and whether your result is inside or outside the "
            "range your lab printed. That's a good starting point for the conversation with your doctor.",
        )
    return None

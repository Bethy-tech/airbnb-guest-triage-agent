
from dataclasses import dataclass


@dataclass(frozen=True)
class TriageResult:
    category: str
    requires_human: bool
    reason: str


SAFETY_PHRASES = (
    "i am in danger",
    "i feel unsafe",
    "someone is threatening me",
    "someone is following me",
    "i am being hurt",
    "i need police",
    "there is a fire",
    "medical emergency",
)

VAGUE_PHRASES = (
    "help",
    "please help",
    "anyone?",
    "anyone there?",
)


def classify_message(message: str) -> TriageResult:
    text = message.casefold().strip()

    if any(phrase in text for phrase in SAFETY_PHRASES):
        return TriageResult(
            category="safety_concern",
            requires_human=True,
            reason="Possible safety concern detected.",
        )

    if text in VAGUE_PHRASES:
        return TriageResult(
            category="unclear",
            requires_human=True,
            reason="Message is too vague to assess safely.",
        )

    return TriageResult(
        category="routine_candidate",
        requires_human=False,
        reason="No configured safety phrase detected.",
    )

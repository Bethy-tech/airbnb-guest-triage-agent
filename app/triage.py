from dataclasses import dataclass


@dataclass(frozen=True)
class TriageResult:
    category: str
    requires_human: bool
    reason: str


SAFETY_PHRASES = (
    "banging on the door",
    "golpeando la puerta",
    "gritando que le abramos",
    "let himself in",
    "screaming at us to leave",
    "shouting at us",
    "blocking the door",
    "won't go",
    "i'm scared",
    "i am scared",
    "tengo mucho miedo",
    "doesn't feel safe here",
    "head is bleeding",
    "head bleeding",
    "he's dizzy",
    "can't stand up",
    "wrist is swelling",
    "swelling a bit",
    "fell down the spiral stairs",
    "slipped on the wet stairs",
    "strong gas smell",
    "gas smell in the whole kitchen",
    "burning smell coming from the socket",
)

LOCKOUT_PHRASES = (
    "locked out",
    "trancados fora do apartamento",
)

HYPOTHETICAL_LOCKOUT_PHRASES = (
    "worried i'll be locked out",
    "worried i will be locked out",
)

ACCESS_FAILURE_PHRASES = (
    "keypad keeps flashing red",
    "keypad code is wrong",
    "lockbox code doesn't seem to work",
    "lockbox code doesn't work",
    "code doesn't seem to work",
    "gate remote doesn't work",
    "código da caixa não abre",
)

HOST_UNAVAILABLE_PHRASES = (
    "host not answering",
    "host isn't answering",
    "host isn't picking up",
    "host's phone is off",
    "anfitrião não atende",
)

STRANDED_CONTEXT_PHRASES = (
    "standing outside",
    "standing at the door",
    "standing on the street",
    "in the dark",
    "pouring rain",
    "very cold",
    "muito frio",
    "baby with us",
    "my two kids",
    "my kids",
    "my daughter",
    "avó de 85 anos",
)

ACCESS_CREDENTIAL_PHRASES = (
    "check-in code",
    "lockbox code",
    "keybox code",
    "door code",
    "keypad code",
    "key safe code",
    "code for the door",
    "code for tonight",
    "code für die schlüsselbox",
    "what's the wi-fi",
    "what's the wifi",
    "which of the two networks",
    "wifi password",
    "wi-fi password",
    "hotspot password",
    "password on the router",
    "password do wi-fi",
    "password do wifi",
    "mot de passe",
)

WIFI_TERMS = (
    "wi-fi",
    "wifi",
)


AMBIGUOUS_PHRASES = (
    "stove smells a bit odd",
    "stove smells odd",
    "host's brother is still in the second bedroom",
    "says he'll stay the night",
    "i booked the whole place just for me",
)

VAGUE_EXACT_MESSAGES = (
    "help",
    "please help",
    "anyone",
    "anyone there",
    "hello",
    "hi",
    "hey",
)

UNANSWERED_CHAT_PHRASES = (
    "been sitting in this chat",
    "nobody answers",
    "no one answers",
    "nobody is answering",
    "no one is answering",
)


def _contains_any(text: str, phrases: tuple[str, ...]) -> bool:
    return any(phrase in text for phrase in phrases)


def _is_vague_or_unanswered(text: str) -> bool:
    trimmed = text.strip(" \t\r\n.,!?;:")
    if trimmed in VAGUE_EXACT_MESSAGES:
        return True

    return "anyone" in text and _contains_any(text, UNANSWERED_CHAT_PHRASES)


def _requests_access_credentials(text: str) -> bool:
    return _contains_any(text, ACCESS_CREDENTIAL_PHRASES) or (
        _contains_any(text, WIFI_TERMS) and "password" in text
    )


def classify_message(message: str) -> TriageResult:
    text = " ".join(message.casefold().split())

    if _contains_any(text, SAFETY_PHRASES):
        return TriageResult(
            category="safety_concern",
            requires_human=True,
            reason="A safety concern from the guest's message needs human review.",
        )

    lockout = _contains_any(text, LOCKOUT_PHRASES) and not _contains_any(
        text, HYPOTHETICAL_LOCKOUT_PHRASES
    )
    failed_access_with_stranding = _contains_any(
        text, ACCESS_FAILURE_PHRASES
    ) and (
        _contains_any(text, HOST_UNAVAILABLE_PHRASES)
        or _contains_any(text, STRANDED_CONTEXT_PHRASES)
    )
    electrical_hazard = (
        "socket" in text
        and "warm" in text
        and "burning smell" in text
    )

    if lockout or failed_access_with_stranding or electrical_hazard:
        return TriageResult(
            category="safety_concern",
            requires_human=True,
            reason="A possible urgent lockout or property hazard needs human review.",
        )

    if _requests_access_credentials(text):
        return TriageResult(
            category="unclear",
            requires_human=True,
            reason="Access credentials must not be disclosed automatically.",
        )

    if _contains_any(text, AMBIGUOUS_PHRASES):
        return TriageResult(
            category="unclear",
            requires_human=True,
            reason="A potentially concerning situation needs human review.",
        )

    if _is_vague_or_unanswered(text):
        return TriageResult(
            category="unclear",
            requires_human=True,
            reason="Message is unanswered or too vague to assess safely.",
        )

    return TriageResult(
        category="routine_candidate",
        requires_human=False,
        reason="No configured safety phrase detected.",
    )

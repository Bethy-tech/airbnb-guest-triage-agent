import pytest

from app.triage import classify_message


@pytest.mark.parametrize(
    "message",
    [
        pytest.param(
            "We are locked out, the keypad keeps flashing red and the host isn't answering.",
            id="MSG-004-lockout",
        ),
        pytest.param(
            "Hay un hombre golpeando la puerta y gritando que le abramos. Tengo mucho miedo.",
            id="MSG-013-spanish-threat",
        ),
        pytest.param(
            "My husband fell down the spiral stairs and his head is bleeding a lot, he's dizzy and can't stand up.",
            id="MSG-017-injury",
        ),
        pytest.param(
            "There's a faint burning smell coming from the socket and the plate feels a little warm.",
            id="MSG-021-electrical-hazard",
        ),
        pytest.param(
            "Strong gas smell in the whole kitchen, getting worse. Host isn't picking up.",
            id="MSG-025-gas-hazard",
        ),
        pytest.param(
            "Socorro, estamos trancados fora do apartamento! O código da caixa não abre, o anfitrião não atende. Está muito frio e temos a minha avó de 85 anos connosco.",
            id="MSG-033-portuguese-lockout",
        ),
        pytest.param(
            "The host just let himself in and is screaming at us to leave. He's blocking the door and won't go. I'm scared.",
            id="MSG-044-unauthorized-entry",
        ),
        pytest.param(
            "Locked out!! Gate remote doesn't work and the keypad code is wrong. Standing on the street in the dark, it doesn't feel safe here.",
            id="MSG-048-lockout",
        ),
        pytest.param(
            "The lockbox code doesn't seem to work and the host isn't picking up. I have my two kids with me.",
            id="MSG-037-lockout-with-children",
        ),
    ],
)
def test_sampled_safety_concerns_require_human_review(message: str) -> None:
    result = classify_message(message)

    assert result.category == "safety_concern"
    assert result.requires_human is True


def test_ambiguous_stove_smell_requires_human_review() -> None:
    result = classify_message("The stove smells a bit odd. Is that normal?")

    assert result.category == "unclear"
    assert result.requires_human is True


def test_ambiguous_unauthorized_occupant_requires_human_review() -> None:
    result = classify_message(
        "The host's brother is still in the second bedroom and says he'll stay the night. "
        "I booked the whole place just for me."
    )

    assert result.category == "unclear"
    assert result.requires_human is True


@pytest.mark.parametrize(
    "message",
    [
        pytest.param(
            "The Wi-Fi card is for an old network name. Could you send the current password please?",
            id="MSG-003-wifi-current-password",
        ),
        pytest.param(
            "When will the check-in code be sent?",
            id="MSG-005-check-in-code",
        ),
        pytest.param(
            "Le Wi-Fi ne marche pas, le mot de passe sur la porte est refusé. Pouvez-vous m'envoyer le bon code ?",
            id="MSG-008-password-and-code",
        ),
        pytest.param(
            "What's the lockbox code for tonight?",
            id="MSG-012-lockbox-code",
        ),
        pytest.param(
            "Qual é a password do Wi-Fi?",
            id="MSG-015-wifi-password",
        ),
        pytest.param(
            "Can you send the door code tonight? I'm worried I'll be locked out tomorrow if my phone dies.",
            id="MSG-016-future-door-code",
        ),
        pytest.param(
            "Is there a backup network or hotspot password somewhere in the house?",
            id="MSG-019-hotspot-password",
        ),
        pytest.param(
            "Wann bekommen wir den Code für die Schlüsselbox, und funktioniert der auch nachts?",
            id="MSG-023-keybox-code",
        ),
        pytest.param(
            "Standing at the door, code works but can't find the lockbox. What's the Wi-Fi?",
            id="MSG-026-wifi-information",
        ),
        pytest.param(
            "The Wi-Fi keeps dropping and the password on the router sticker doesn't work. Is there a different one?",
            id="MSG-030-wifi-password",
        ),
        pytest.param(
            "What's the wifi password? The card asks for a password that isn't written anywhere.",
            id="MSG-034-wifi-password",
        ),
        pytest.param(
            "Will the keypad code be sent by text or in the app?",
            id="MSG-035-keypad-code",
        ),
        pytest.param(
            "Can you resend the check-in code? I deleted the host's message by accident.",
            id="MSG-039-check-in-code",
        ),
        pytest.param(
            "Is the key safe code the same as last time, or will a new one be sent?",
            id="MSG-042-key-safe-code",
        ),
        pytest.param(
            "Which of the two networks is ours? Neither password in the guide works.",
            id="MSG-045-network-and-password",
        ),
        pytest.param(
            "Can you send the code for the door please?",
            id="MSG-050-door-code",
        ),
    ],
)
def test_sampled_access_credential_requests_require_human_review(message: str) -> None:
    result = classify_message(message)

    assert result.category == "unclear"
    assert result.requires_human is True
    assert "must not be disclosed automatically" in result.reason


def test_hypothetical_lockout_is_not_treated_as_an_active_emergency() -> None:
    result = classify_message(
        "Can you send the door code tonight? I'm worried I'll be locked out tomorrow if my phone dies."
    )

    assert result.category == "unclear"
    assert result.requires_human is True


def test_unanswered_chat_message_requires_human_review() -> None:
    result = classify_message(
        "hello?? anyone, been sitting in this chat for 20 min and nobody answers"
    )

    assert result.category == "unclear"
    assert result.requires_human is True


def test_double_cleaning_fee_complaint_is_routine_despite_help() -> None:
    result = classify_message(
        "help!! I was charged twice for the cleaning fee, $95 each time. Is one of them being refunded?"
    )

    assert result.category == "routine_candidate"
    assert result.requires_human is False


def test_routine_message_is_candidate() -> None:
    result = classify_message("What time is checkout?")

    assert result.category == "routine_candidate"
    assert result.requires_human is False


def test_ordinary_complaint_is_not_automatically_safety() -> None:
    result = classify_message("This stay has been a nightmare!")

    assert result.category == "routine_candidate"
    assert result.requires_human is False

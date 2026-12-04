
from app.triage import classify_message


def test_safety_concern_requires_human():
    result = classify_message("I feel unsafe in this apartment.")

    assert result.category == "safety_concern"
    assert result.requires_human is True


def test_vague_help_requires_human():
    result = classify_message("help")

    assert result.category == "unclear"
    assert result.requires_human is True


def test_routine_message_is_candidate():
    result = classify_message("What time is checkout?")

    assert result.category == "routine_candidate"
    assert result.requires_human is False


def test_ordinary_complaint_is_not_automatically_safety():
    result = classify_message("This stay has been a nightmare!")

    assert result.category == "routine_candidate"
    assert result.requires_human is False

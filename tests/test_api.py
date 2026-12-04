import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_message_with_known_demo_booking_is_accepted() -> None:
    response = client.post(
        "/v1/messages",
        json={"booking_id": "DEMO-1001", "message": "Could you share check-in details?"},
    )

    assert response.status_code == 202
    assert response.json() == {
        "booking_id": "DEMO-1001",
        "status": "received",
        "triage_category": "routine_candidate",
        "requires_human_review": False,
        "reason": "No configured safety phrase detected.",
    }


def test_safety_concern_is_flagged_for_human_review_without_a_reply() -> None:
    response = client.post(
        "/v1/messages",
        json={
            "booking_id": "DEMO-1001",
            "message": "Locked out!! Gate remote doesn't work and it doesn't feel safe here.",
        },
    )

    assert response.status_code == 202
    assert response.json() == {
        "booking_id": "DEMO-1001",
        "status": "received",
        "triage_category": "safety_concern",
        "requires_human_review": True,
        "reason": "A safety concern from the guest's message needs human review.",
    }


def test_message_with_unknown_booking_is_rejected_without_classification(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "app.api.routes.classify_message",
        lambda _: pytest.fail("Message should not be classified for an unknown booking"),
    )
    response = client.post(
        "/v1/messages",
        json={"booking_id": "DEMO-9999", "message": "Hello"},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Booking not found"}


@pytest.mark.parametrize(
    "payload",
    [
        {"booking_id": "DEMO-1001", "message": "   "},
        {"booking_id": "   ", "message": "Hello"},
        {"booking_id": "DEMO-1001"},
        {"booking_id": "DEMO-1001", "message": "Hello", "extra": "not allowed"},
    ],
)
def test_invalid_message_input_returns_422(payload: dict[str, str]) -> None:
    response = client.post("/v1/messages", json=payload)

    assert response.status_code == 422

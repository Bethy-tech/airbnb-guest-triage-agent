from fastapi import APIRouter, Depends, HTTPException

from app.repositories import BookingRepository, get_booking_repository
from app.schemas import HealthResponse, MessageRequest, MessageResponse
from app.triage import classify_message

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["health"])
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.post(
    "/v1/messages",
    response_model=MessageResponse,
    status_code=202,
    tags=["messages"],
)
def receive_message(
    request: MessageRequest,
    repository: BookingRepository = Depends(get_booking_repository),
) -> MessageResponse:
    booking = repository.lookup_by_id(request.booking_id)
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")

    triage = classify_message(request.message)
    return MessageResponse(
        booking_id=booking.booking_id,
        status="received",
        triage_category=triage.category,
        requires_human_review=triage.requires_human,
        reason=triage.reason,
    )

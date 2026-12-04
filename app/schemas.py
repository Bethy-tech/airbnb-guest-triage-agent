from pydantic import BaseModel, ConfigDict, Field


class MessageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    booking_id: str = Field(min_length=1, max_length=64)
    message: str = Field(min_length=1, max_length=4000)


class MessageResponse(BaseModel):
    booking_id: str
    status: str
    triage_category: str
    requires_human_review: bool
    reason: str


class HealthResponse(BaseModel):
    status: str

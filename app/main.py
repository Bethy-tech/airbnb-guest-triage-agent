from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="Guest Message Triage API",
    description=(
        "Backend foundation using fictional demo bookings only. "
        "Messages are classified locally and are not stored or automatically answered."
    ),
    version="0.1.0",
)
app.include_router(router)

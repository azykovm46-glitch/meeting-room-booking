from fastapi import FastAPI

from app.routers import system


app = FastAPI(
    title="Meeting Room Booking API",
    version="1.0.0"
)

app.include_router(system.router, prefix="/api/v1")
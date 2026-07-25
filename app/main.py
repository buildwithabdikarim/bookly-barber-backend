from fastapi import FastAPI

from app.api.v1.router import api_router
from app.core.config import get_settings

settings = get_settings()


app = FastAPI(
    title=settings.app_name,
    description="Appointment booking system for barbers in Somalia",
    version="1.0.0",
    debug=settings.app_debug,
)

app.include_router(api_router, prefix=settings.api_prefix)

@app.get("/")
def home():
    return {"status": "ok"}
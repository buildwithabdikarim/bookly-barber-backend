from fastapi import FastAPI
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Appointment booking system for barbers",
    version="1.0.0"
)

@app.get("/health")
def home():
    return {"message": "Welcome to the Bookly Barber API!"}
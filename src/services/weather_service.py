"""Mock weather service, replaceable by a live weather provider."""
from __future__ import annotations
from src.schemas.travel import TravelPlanRequest
class MockWeatherService:
    def get_forecast(self, request: TravelPlanRequest) -> dict:
        return {"destination": request.destination, "date_range": f"{request.departure_date.isoformat()} to {request.return_date.isoformat()}", "summary": "Mock forecast: mild temperatures with occasional showers.", "temperature_c": {"low": 14, "high": 24}, "advisory": "Pack a light waterproof layer and comfortable walking shoes.", "source": "mock"}

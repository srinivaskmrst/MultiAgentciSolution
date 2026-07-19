"""Mock hotel service, replaceable by a live hotel provider."""
from __future__ import annotations
from src.schemas.travel import TravelPlanRequest
class MockHotelService:
    def search(self, request: TravelPlanRequest) -> list[dict]:
        return [
            {"name": f"Mock Central {request.destination} Hotel", "rating": 4.4, "nightly_price": 7_800, "total_price": 7_800 * request.nights, "currency": request.budget_currency, "area": "City Centre"},
            {"name": f"Demo Riverside {request.destination}", "rating": 4.6, "nightly_price": 10_500, "total_price": 10_500 * request.nights, "currency": request.budget_currency, "area": "Riverside"},
        ]

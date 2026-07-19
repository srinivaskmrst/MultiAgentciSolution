"""Mock flight service, replaceable by a live flight provider."""
from __future__ import annotations
from src.schemas.travel import TravelPlanRequest
class MockFlightService:
    def search(self, request: TravelPlanRequest) -> list[dict]:
        multiplier = request.adults
        return [
            {"provider": "MockAir", "flight_number": "MA 201", "origin": request.origin, "destination": request.destination, "departure": f"{request.departure_date.isoformat()}T09:10", "arrival": f"{request.departure_date.isoformat()}T16:30", "stops": 1, "total_price": 42_000 * multiplier, "currency": request.budget_currency},
            {"provider": "DemoJet", "flight_number": "DJ 451", "origin": request.origin, "destination": request.destination, "departure": f"{request.departure_date.isoformat()}T13:45", "arrival": f"{request.departure_date.isoformat()}T21:05", "stops": 0, "total_price": 55_000 * multiplier, "currency": request.budget_currency},
        ]

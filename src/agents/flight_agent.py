"""Independent Flight Agent."""
from src.schemas.travel import TravelPlanRequest
from src.services.flight_service import MockFlightService
class FlightAgent:
    def __init__(self, service: MockFlightService | None = None) -> None:
        self._service = service or MockFlightService()
    def run(self, request: TravelPlanRequest) -> dict:
        return {"flight_results": self._service.search(request)}

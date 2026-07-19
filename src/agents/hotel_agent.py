"""Independent Hotel Agent."""
from src.schemas.travel import TravelPlanRequest
from src.services.hotel_service import MockHotelService
class HotelAgent:
    def __init__(self, service: MockHotelService | None = None) -> None:
        self._service = service or MockHotelService()
    def run(self, request: TravelPlanRequest) -> dict:
        return {"hotel_results": self._service.search(request)}

"""Independent Weather Agent."""
from src.schemas.travel import TravelPlanRequest
from src.services.weather_service import MockWeatherService
class WeatherAgent:
    def __init__(self, service: MockWeatherService | None = None) -> None:
        self._service = service or MockWeatherService()
    def run(self, request: TravelPlanRequest) -> dict:
        return {"weather_results": self._service.get_forecast(request)}

"""Provider adapters; mock implementations are deterministic for demos and tests."""
from src.services.flight_service import MockFlightService
from src.services.hotel_service import MockHotelService
from src.services.weather_service import MockWeatherService
__all__ = ["MockFlightService", "MockHotelService", "MockWeatherService"]

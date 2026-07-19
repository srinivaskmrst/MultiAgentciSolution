"""Independent Itinerary Agent."""
from datetime import timedelta
from src.schemas.travel import TravelPlanRequest
class ItineraryAgent:
    def run(self, request: TravelPlanRequest, flights: list[dict], hotels: list[dict], weather: dict, budget: dict) -> dict:
        daily_plan = []
        for offset in range(request.nights):
            day = request.departure_date + timedelta(days=offset)
            daily_plan.append({"date": day.isoformat(), "title": f"Day {offset + 1} in {request.destination}", "suggestion": "Explore a landmark, local food, and a walkable neighbourhood."})
        return {"workflow_status": "completed", "itinerary": {"summary": f"{request.nights}-night mock itinerary from {request.origin} to {request.destination}.", "recommended_flight": flights[0] if flights else None, "recommended_hotel": hotels[0] if hotels else None, "weather_advisory": weather.get("advisory"), "budget_summary": budget, "daily_plan": daily_plan, "preferences_considered": request.traveler_preferences}}

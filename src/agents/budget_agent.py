"""Independent Budget Agent."""
from src.schemas.travel import TravelPlanRequest
class BudgetAgent:
    def run(self, request: TravelPlanRequest, flights: list[dict], hotels: list[dict]) -> dict:
        flight_cost = min((item["total_price"] for item in flights), default=0)
        hotel_cost = min((item["total_price"] for item in hotels), default=0)
        daily_expenses = 4_000 * request.adults * request.nights
        total = flight_cost + hotel_cost + daily_expenses
        return {"budget_result": {"currency": request.budget_currency, "flight_cost": flight_cost, "hotel_cost": hotel_cost, "daily_expenses": daily_expenses, "total_estimated_cost": total, "budget_amount": request.budget_amount, "remaining_budget": request.budget_amount - total if request.budget_amount is not None else None, "within_budget": None if request.budget_amount is None else total <= request.budget_amount}}

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.llm.llm_provider import GeminiLLMProvider
from src.tools.search_tool import DuffelLiveClient


@dataclass
class TravelRequest:
	origin_iata: str
	destination_iata: str
	departure_date: str
	return_date: str
	adults: int = 1
	budget_currency: str = "USD"
	budget_amount: float | None = None
	traveler_preferences: str = ""


class AITravellerAgent:
	"""Collects live travel data and asks Gemini to produce a student-demo itinerary."""

	def __init__(
		self,
		duffel_client: DuffelLiveClient | None = None,
		llm_provider: GeminiLLMProvider | None = None,
	) -> None:
		self.duffel = duffel_client or DuffelLiveClient()
		self.llm = llm_provider or GeminiLLMProvider()

	def create_live_plan(self, request: TravelRequest) -> dict[str, Any]:
		if not self.duffel.is_configured:
			raise ValueError("Duffel API token is required for live flight extraction.")
		if not self.llm.is_configured:
			raise ValueError("Gemini API key is required for LLM itinerary generation.")

		duffel_data = self.duffel.collect_live_search(
			origin_iata=request.origin_iata,
			destination_iata=request.destination_iata,
			departure_date=request.departure_date,
			return_date=request.return_date,
			adults=request.adults,
		)

		live_payload: dict[str, Any] = {
			"request": {
				"origin_iata": request.origin_iata,
				"destination_iata": request.destination_iata,
				"departure_date": request.departure_date,
				"return_date": request.return_date,
				"adults": request.adults,
				"budget_currency": request.budget_currency,
				"budget_amount": request.budget_amount,
				"traveler_preferences": request.traveler_preferences,
			},
			"duffel": {
				"flights": duffel_data.flights,
				"hotels": duffel_data.hotels,
				"activities": duffel_data.activities,
			},
			"live_errors": duffel_data.errors,
		}

		prompt = (
			"You are an expert AI travel planner. "
			"Create a concise, practical itinerary with these sections: "
			"1) Best flight options, 2) Best hotel options, 3) Suggested activities, "
			"4) Cost estimate breakdown, 5) Final recommendation. "
			"Never invent options that are not in the live data."
		)

		plan_text = self.llm.generate_travel_plan(prompt=prompt, live_data=live_payload)

		return {
			"itinerary": plan_text,
			"live_data": live_payload,
			"meta": {
				"used_live_duffel": True,
				"used_gemini": True,
			},
		}


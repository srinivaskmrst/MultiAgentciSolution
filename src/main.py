from __future__ import annotations

import json
from dotenv import load_dotenv

from src.agents.react_agent import AITravellerAgent, TravelRequest

load_dotenv()


def run_demo() -> None:
	"""Simple CLI demo using live APIs configured via environment variables."""
	agent = AITravellerAgent()
	request = TravelRequest(
		origin_iata="BLR",
		destination_iata="DXB",
		departure_date="2026-09-10",
		return_date="2026-09-15",
		adults=1,
		budget_currency="USD",
		budget_amount=1200,
		traveler_preferences="Cultural attractions, local food, and centrally located hotel",
	)

	result = agent.create_live_plan(request)
	print(json.dumps(result, indent=2))


if __name__ == "__main__":
	run_demo()


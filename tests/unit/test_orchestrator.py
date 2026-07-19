from src.agents.react_agent import AITravellerAgent, TravelRequest


class FakeDuffel:
	is_configured = True

	def collect_live_search(self, **kwargs):
		class _Result:
			flights = [{"owner_name": "Sample Air", "price_total": "250", "currency": "USD"}]
			hotels = []
			activities = []
			errors = []

		return _Result()


class FakeGemini:
	is_configured = True

	def generate_travel_plan(self, prompt, live_data):
		assert live_data["duffel"]["flights"]
		return "Live itinerary generated"


def test_create_live_plan_combines_live_sources() -> None:
	agent = AITravellerAgent(
		duffel_client=FakeDuffel(),
		llm_provider=FakeGemini(),
	)
	request = TravelRequest(
		origin_iata="BLR",
		destination_iata="DXB",
		departure_date="2026-09-10",
		return_date="2026-09-15",
	)

	result = agent.create_live_plan(request)

	assert result["itinerary"] == "Live itinerary generated"
	assert result["live_data"]["duffel"]["flights"][0]["owner_name"] == "Sample Air"


def test_create_live_plan_requires_live_keys() -> None:
	class MissingDuffel:
		is_configured = False

	class MissingGemini:
		is_configured = False

	agent = AITravellerAgent(
		duffel_client=MissingDuffel(),
		llm_provider=MissingGemini(),
	)
	request = TravelRequest(
		origin_iata="BLR",
		destination_iata="DXB",
		departure_date="2026-09-10",
		return_date="2026-09-15",
	)

	try:
		agent.create_live_plan(request)
		assert False, "Expected ValueError for missing keys"
	except ValueError as exc:
		assert "Duffel API token" in str(exc)


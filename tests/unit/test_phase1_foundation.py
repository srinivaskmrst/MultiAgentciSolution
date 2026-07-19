from fastapi.testclient import TestClient
from api.main import app
from src.config.settings import Settings
from src.graph.travel_graph import build_travel_graph
from src.schemas.travel import TravelPlanRequest
from src.state.agent_state import create_initial_state

def test_health() -> None:
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}

def test_phase_two_graph() -> None:
    request = TravelPlanRequest(user_query="I want to travel from Hyderabad to London from Aug 10 to Aug 15 with a budget of ₹1 lakh.")
    result = build_travel_graph().invoke(create_initial_state(user_query=request.user_query, travel_request=request.model_dump(mode="json")))
    assert result["workflow_status"] == "completed"
    assert len(result["flight_results"]) == 2
    assert result["budget_result"]["budget_amount"] == 100_000

def test_travel_plan_endpoint_accepts_natural_language() -> None:
    with TestClient(app) as client:
        response = client.post("/api/v1/travel/plan", json={"user_query": "I want to travel from Hyderabad to London from Aug 10 to Aug 15 with a budget of ₹1 lakh."})
    assert response.status_code == 200
    assert response.json()["workflow_status"] == "completed"

def test_azure_settings() -> None:
    settings = Settings(llm_provider="azure_openai", azure_openai_api_key="key", azure_openai_endpoint="https://example.openai.azure.com", azure_openai_deployment="travel-planner")
    assert settings.llm_is_configured is True

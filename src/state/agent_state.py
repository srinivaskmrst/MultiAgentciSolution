"""Shared state contract for every agent in the travel workflow."""
import operator
from typing import Annotated, Any, TypedDict
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
class AgentState(TypedDict, total=False):
    messages: Annotated[list[AnyMessage], add_messages]
    user_query: str
    travel_request: dict[str, Any]
    flight_results: list[dict[str, Any]]
    hotel_results: list[dict[str, Any]]
    weather_results: dict[str, Any]
    budget_result: dict[str, Any]
    itinerary: dict[str, Any] | str | None
    retrieved_memories: list[dict[str, Any]]
    user_preferences: dict[str, Any]
    errors: Annotated[list[str], operator.add]
    workflow_status: str

def create_initial_state(*, user_query: str, user_preferences: dict[str, Any] | None = None, travel_request: dict[str, Any] | None = None) -> AgentState:
    """Create complete deterministic state for one workflow execution."""
    return {"messages": [], "user_query": user_query, "travel_request": travel_request or {}, "flight_results": [], "hotel_results": [], "weather_results": {}, "budget_result": {}, "itinerary": None, "retrieved_memories": [], "user_preferences": user_preferences or {}, "errors": [], "workflow_status": "created"}

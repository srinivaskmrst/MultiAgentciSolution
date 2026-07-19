"""Production-ready Phase 2 multi-agent LangGraph workflow."""
from __future__ import annotations
import logging
from dataclasses import dataclass
from typing import Callable
from langgraph.graph import END, START, StateGraph
from src.agents import BudgetAgent, FlightAgent, HotelAgent, ItineraryAgent, SupervisorAgent, WeatherAgent
from src.schemas.travel import TravelPlanRequest
from src.state.agent_state import AgentState
logger = logging.getLogger("travel_planner.graph")

@dataclass(frozen=True)
class WorkflowAgents:
    supervisor: SupervisorAgent
    flight: FlightAgent
    hotel: HotelAgent
    weather: WeatherAgent
    budget: BudgetAgent
    itinerary: ItineraryAgent

def default_agents() -> WorkflowAgents:
    """Composition root for default service-backed agents."""
    return WorkflowAgents(SupervisorAgent(), FlightAgent(), HotelAgent(), WeatherAgent(), BudgetAgent(), ItineraryAgent())

def _request(state: AgentState) -> TravelPlanRequest:
    return TravelPlanRequest.model_validate(state["travel_request"])

def _safe(name: str, action: Callable[[], dict]) -> dict:
    try:
        return action()
    except Exception as exc:
        logger.exception("agent_execution_failed agent=%s", name)
        return {"errors": [f"{name} failed: {exc}"]}

def build_travel_graph(agents: WorkflowAgents | None = None):
    """Compile supervisor -> parallel research -> budget -> itinerary workflow."""
    runtime = agents or default_agents()
    graph = StateGraph(AgentState)
    graph.add_node("supervisor", lambda state: _safe("supervisor", lambda: runtime.supervisor.run(_request(state))))
    graph.add_node("flight_agent", lambda state: _safe("flight_agent", lambda: runtime.flight.run(_request(state))))
    graph.add_node("hotel_agent", lambda state: _safe("hotel_agent", lambda: runtime.hotel.run(_request(state))))
    graph.add_node("weather_agent", lambda state: _safe("weather_agent", lambda: runtime.weather.run(_request(state))))
    graph.add_node("budget_agent", lambda state: _safe("budget_agent", lambda: runtime.budget.run(_request(state), state.get("flight_results", []), state.get("hotel_results", []))))
    graph.add_node("itinerary_agent", lambda state: _safe("itinerary_agent", lambda: runtime.itinerary.run(_request(state), state.get("flight_results", []), state.get("hotel_results", []), state.get("weather_results", {}), state.get("budget_result", {}))))
    graph.add_edge(START, "supervisor")
    graph.add_edge("supervisor", "flight_agent")
    graph.add_edge("supervisor", "hotel_agent")
    graph.add_edge("supervisor", "weather_agent")
    graph.add_edge("flight_agent", "budget_agent")
    graph.add_edge("hotel_agent", "budget_agent")
    graph.add_edge("weather_agent", "budget_agent")
    graph.add_edge("budget_agent", "itinerary_agent")
    graph.add_edge("itinerary_agent", END)
    return graph.compile()

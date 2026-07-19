"""FastAPI entry point for the Multi-Agent AI Travel Planner."""
import logging
from contextlib import asynccontextmanager
from functools import lru_cache
from typing import AsyncIterator
from fastapi import FastAPI, HTTPException, status
from src.config import get_settings
from src.graph import build_travel_graph
from src.schemas.travel import TravelPlanRequest, TravelPlanResponse
from src.schemas.workflow import HealthResponse, WorkflowBootstrapRequest, WorkflowBootstrapResponse
from src.state import create_initial_state
from src.utils.logging import RequestContextMiddleware, configure_logging
logger = logging.getLogger("travel_planner.api")

@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    settings = get_settings(); configure_logging(settings)
    logger.info("application_started environment=%s provider=%s", settings.app_env, settings.llm_provider)
    yield
    logger.info("application_stopped")

@lru_cache
def get_travel_graph():
    return build_travel_graph()

def create_app() -> FastAPI:
    application = FastAPI(title="Multi-Agent AI Travel Planner", version="0.2.0", lifespan=lifespan)
    application.add_middleware(RequestContextMiddleware)
    @application.get("/health", response_model=HealthResponse, tags=["Operations"])
    async def health() -> HealthResponse:
        return HealthResponse()
    @application.post("/api/v1/workflows/bootstrap", response_model=WorkflowBootstrapResponse, tags=["Workflows"])
    async def bootstrap_workflow(payload: WorkflowBootstrapRequest) -> WorkflowBootstrapResponse:
        return WorkflowBootstrapResponse(workflow_status="initialized", user_query=payload.user_query)
    @application.post("/api/v1/travel/plan", response_model=TravelPlanResponse, tags=["Travel"])
    async def create_travel_plan(payload: TravelPlanRequest) -> TravelPlanResponse:
        try:
            details = payload.model_dump(mode="json")
            result = get_travel_graph().invoke(create_initial_state(user_query=payload.user_query, user_preferences={"traveler_preferences": payload.traveler_preferences}, travel_request=details))
            return TravelPlanResponse(workflow_status=result.get("workflow_status", "failed"), request=details, flights=result.get("flight_results", []), hotels=result.get("hotel_results", []), weather=result.get("weather_results", {}), budget=result.get("budget_result", {}), itinerary=result.get("itinerary") or {}, errors=result.get("errors", []))
        except Exception as exc:
            logger.exception("travel_plan_failed")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to create a travel plan.") from exc
    return application
app = create_app()

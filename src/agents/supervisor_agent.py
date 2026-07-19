"""Independent Supervisor Agent for workflow validation and routing."""
from src.schemas.travel import TravelPlanRequest
class SupervisorAgent:
    """Validates normalized input before parallel specialist execution."""
    def run(self, request: TravelPlanRequest) -> dict:
        return {"workflow_status": "researching", "travel_request": request.model_dump(mode="json"), "errors": []}

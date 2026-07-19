"""Workflow API contracts."""
from typing import Any
from pydantic import BaseModel, ConfigDict, Field
class HealthResponse(BaseModel):
    status: str = "ok"
class WorkflowBootstrapRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    user_query: str = Field(min_length=3, max_length=10_000)
    user_preferences: dict[str, Any] = Field(default_factory=dict)
class WorkflowBootstrapResponse(BaseModel):
    workflow_status: str
    user_query: str
    errors: list[str] = Field(default_factory=list)

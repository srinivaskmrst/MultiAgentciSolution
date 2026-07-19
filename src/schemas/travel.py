"""Travel planning request and response contracts."""
from __future__ import annotations
import re
from datetime import date
from typing import Any
from pydantic import BaseModel, ConfigDict, Field, model_validator

_MONTHS = {name: index for index, name in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1)}

def _parse_date(value: str, fallback_year: int) -> date:
    match = re.fullmatch(r"([A-Za-z]{3,9})\s+(\d{1,2})(?:,?\s*(\d{4}))?", value.strip())
    if not match or match.group(1).lower()[:3] not in _MONTHS:
        raise ValueError(f"Unsupported travel date: {value}")
    return date(int(match.group(3) or fallback_year), _MONTHS[match.group(1).lower()[:3]], int(match.group(2)))

def _query_values(query: str) -> dict[str, Any]:
    values: dict[str, Any] = {}
    cities = re.search(r"\bfrom\s+([A-Za-z][A-Za-z .'-]*?)\s+to\s+([A-Za-z][A-Za-z .'-]*?)(?=\s+(?:from|on|with|for|under|budget)\b|[.,]|$)", query, re.I)
    if cities:
        values["origin"], values["destination"] = cities.group(1).strip(), cities.group(2).strip()
    dates = re.search(r"\b(?:from|on)\s+([A-Za-z]{3,9}\s+\d{1,2}(?:,?\s+\d{4})?)\s+to\s+([A-Za-z]{3,9}\s+\d{1,2}(?:,?\s+\d{4})?)", query, re.I)
    if dates:
        values["departure_date"] = _parse_date(dates.group(1), date.today().year)
        values["return_date"] = _parse_date(dates.group(2), values["departure_date"].year)
    rupees = re.search(r"(?:₹|INR\s*)([\d,.]+)\s*(lakh|lac)?", query, re.I)
    if rupees:
        amount = float(rupees.group(1).replace(",", ""))
        values["budget_amount"] = amount * 100_000 if rupees.group(2) else amount
        values["budget_currency"] = "INR"
    return values

class TravelPlanRequest(BaseModel):
    """Input accepted as a natural-language query, structured fields, or both."""
    model_config = ConfigDict(str_strip_whitespace=True)
    user_query: str = Field(min_length=3, max_length=10_000)
    origin: str | None = None
    destination: str | None = None
    departure_date: date | None = None
    return_date: date | None = None
    adults: int = Field(default=1, ge=1, le=9)
    budget_currency: str = Field(default="INR", min_length=3, max_length=3)
    budget_amount: float | None = Field(default=None, gt=0)
    traveler_preferences: str = ""

    @model_validator(mode="after")
    def hydrate_from_query(self) -> "TravelPlanRequest":
        values = _query_values(self.user_query)
        for field_name, value in values.items():
            if getattr(self, field_name) is None:
                setattr(self, field_name, value)
        if not self.origin or not self.destination or not self.departure_date or not self.return_date:
            raise ValueError("Provide origin, destination, departure_date, and return_date, or include them in the query.")
        if self.return_date <= self.departure_date:
            raise ValueError("return_date must be after departure_date.")
        self.budget_currency = self.budget_currency.upper()
        return self

    @property
    def nights(self) -> int:
        return (self.return_date - self.departure_date).days

class TravelPlanResponse(BaseModel):
    """Completed mock travel plan produced by the Phase 2 graph."""
    workflow_status: str
    request: dict[str, Any]
    flights: list[dict[str, Any]]
    hotels: list[dict[str, Any]]
    weather: dict[str, Any]
    budget: dict[str, Any]
    itinerary: dict[str, Any]
    errors: list[str] = Field(default_factory=list)

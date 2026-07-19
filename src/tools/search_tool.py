from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import httpx


@dataclass
class LiveSearchResult:
	flights: list[dict[str, Any]]
	hotels: list[dict[str, Any]]
	activities: list[dict[str, Any]]
	errors: list[str]


class DuffelLiveClient:
	def __init__(self) -> None:
		self.api_token = os.getenv("DUFFEL_API_TOKEN", "")
		self.base_url = os.getenv("DUFFEL_BASE_URL", "https://api.duffel.com")
		self.api_version = os.getenv("DUFFEL_API_VERSION", "v2")

	@property
	def is_configured(self) -> bool:
		return bool(self.api_token)

	def _headers(self) -> dict[str, str]:
		if not self.api_token:
			raise ValueError("Duffel API token is not configured.")
		return {
			"Authorization": f"Bearer {self.api_token}",
			"Duffel-Version": self.api_version,
			"Content-Type": "application/json",
		}

	def search_flights(
		self,
		origin_iata: str,
		destination_iata: str,
		departure_date: str,
		return_date: str,
		adults: int = 1,
		max_results: int = 5,
	) -> list[dict[str, Any]]:
		if not self.is_configured:
			raise ValueError("Duffel API token is not configured.")

		slices: list[dict[str, str]] = [
			{
				"origin": origin_iata,
				"destination": destination_iata,
				"departure_date": departure_date,
			}
		]
		if return_date:
			slices.append(
				{
					"origin": destination_iata,
					"destination": origin_iata,
					"departure_date": return_date,
				}
			)

		request_payload = {
			"data": {
				"slices": slices,
				"passengers": [{"type": "adult"} for _ in range(adults)],
				"cabin_class": "economy",
			}
		}

		with httpx.Client(timeout=30.0) as client:
			create_request = client.post(
				f"{self.base_url}/air/offer_requests",
				headers=self._headers(),
				json=request_payload,
			)
			create_request.raise_for_status()
			offer_request_id = create_request.json().get("data", {}).get("id")
			if not offer_request_id:
				return []

			offers_response = client.get(
				f"{self.base_url}/air/offers",
				headers=self._headers(),
				params={"offer_request_id": offer_request_id, "limit": max_results},
			)
			offers_response.raise_for_status()
			raw = offers_response.json().get("data", [])

		formatted: list[dict[str, Any]] = []
		for item in raw[:max_results]:
			total_amount = item.get("total_amount")
			total_currency = item.get("total_currency")
			slices_data = item.get("slices") or []
			first_slice = slices_data[0] if slices_data else {}
			first_segment = (first_slice.get("segments") or [{}])[0]
			owner = item.get("owner") or {}
			formatted.append(
				{
					"offer_id": item.get("id"),
					"price_total": total_amount,
					"currency": total_currency,
					"owner_name": owner.get("name"),
					"owner_iata_code": owner.get("iata_code"),
					"departure": {
						"iata_code": first_segment.get("origin", {}).get("iata_code"),
						"at": first_segment.get("departing_at"),
					},
					"arrival": {
						"iata_code": first_segment.get("destination", {}).get("iata_code"),
						"at": first_segment.get("arriving_at"),
					},
					"slice_count": len(slices_data),
				}
			)
		return formatted

	def collect_live_search(
		self,
		*,
		origin_iata: str,
		destination_iata: str,
		departure_date: str,
		return_date: str,
		adults: int,
	) -> LiveSearchResult:
		flights: list[dict[str, Any]] = []
		hotels: list[dict[str, Any]] = []
		activities: list[dict[str, Any]] = []
		errors: list[str] = []

		try:
			flights = self.search_flights(
				origin_iata,
				destination_iata,
				departure_date,
				return_date,
				adults=adults,
			)
		except Exception as exc:  # pragma: no cover - network variability
			errors.append(f"Duffel flights error: {exc}")

		errors.append("Duffel currently supplies flights in this implementation. Hotels and activities are not available from Duffel endpoints here.")

		return LiveSearchResult(flights=flights, hotels=hotels, activities=activities, errors=errors)


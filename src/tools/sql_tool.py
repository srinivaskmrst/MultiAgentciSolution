from __future__ import annotations

import hashlib
import os
import time
from typing import Any

import httpx


class HotelbedsLiveClient:
	"""Optional Hotelbeds integration for additional inventory."""

	def __init__(self) -> None:
		self.api_key = os.getenv("HOTELBEDS_API_KEY", "")
		self.secret = os.getenv("HOTELBEDS_SECRET", "")
		self.base_url = os.getenv("HOTELBEDS_BASE_URL", "https://api.test.hotelbeds.com")

	@property
	def is_configured(self) -> bool:
		return bool(self.api_key and self.secret)

	def _headers(self) -> dict[str, str]:
		ts = str(int(time.time()))
		signature = hashlib.sha256(f"{self.api_key}{self.secret}{ts}".encode("utf-8")).hexdigest()
		return {
			"Api-key": self.api_key,
			"X-Signature": signature,
			"Accept": "application/json",
			"Content-Type": "application/json",
		}

	def search_hotels(
		self,
		destination_code: str,
		check_in: str,
		check_out: str,
		adults: int = 1,
		rooms: int = 1,
	) -> list[dict[str, Any]]:
		if not self.is_configured:
			return []

		body = {
			"stay": {"checkIn": check_in, "checkOut": check_out},
			"occupancies": [
				{
					"rooms": rooms,
					"adults": adults,
					"children": 0,
				}
			],
			"destination": {"code": destination_code},
		}

		with httpx.Client(timeout=35.0) as client:
			response = client.post(
				f"{self.base_url}/hotel-api/1.0/hotels",
				headers=self._headers(),
				json=body,
			)
			response.raise_for_status()
			raw = response.json()

		hotels = raw.get("hotels", {}).get("hotels", [])
		formatted: list[dict[str, Any]] = []
		for h in hotels[:8]:
			min_rate = h.get("minRate")
			currency = h.get("currency")
			formatted.append(
				{
					"code": h.get("code"),
					"name": h.get("name"),
					"destination_code": destination_code,
					"min_rate": min_rate,
					"currency": currency,
				}
			)
		return formatted


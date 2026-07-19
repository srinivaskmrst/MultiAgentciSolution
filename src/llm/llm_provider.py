from __future__ import annotations

import json
import os
from typing import Any

import httpx


class GeminiLLMProvider:
	"""Thin Gemini REST client used by the travel agent."""

	def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
		self.api_key = api_key or os.getenv("GEMINI_API_KEY")
		self.model = model or os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
		self.base_url = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com")

	@property
	def is_configured(self) -> bool:
		return bool(self.api_key)

	def generate_travel_plan(self, prompt: str, live_data: dict[str, Any]) -> str:
		if not self.api_key:
			raise ValueError("Gemini API key is not configured.")

		payload = {
			"contents": [
				{
					"parts": [
						{
							"text": (
								f"{prompt}\n\n"
								"Use only the supplied live API data. "
								"If data for a section is missing, clearly state that it was unavailable from live APIs.\n\n"
								f"Live data JSON:\n{json.dumps(live_data, indent=2)}"
							)
						}
					]
				}
			],
			"generationConfig": {
				"temperature": 0.3,
				"maxOutputTokens": 1400,
			},
		}

		url = f"{self.base_url}/v1beta/models/{self.model}:generateContent"
		with httpx.Client(timeout=40.0) as client:
			response = client.post(url, params={"key": self.api_key}, json=payload)
			response.raise_for_status()
			data = response.json()

		candidates = data.get("candidates", [])
		if not candidates:
			return "Gemini returned no candidates for this request."

		parts = candidates[0].get("content", {}).get("parts", [])
		text_parts = [part.get("text", "") for part in parts if isinstance(part, dict)]
		return "\n".join(t for t in text_parts if t).strip() or "No textual itinerary returned by Gemini."


# AI Traveller Agent (Live Data)

This project implements a live AI Traveller Agent that combines:

- Gemini API for LLM itinerary generation
- Duffel API for live flight offers

No static travel datasets are used in the planning flow.

## Quickstart

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a local environment file from the example and fill real keys.
4. Run API:

```powershell
.\scripts\run_api.ps1
```

## Environment Variables

Copy values from `.env.example` into your local `.env`:

- `GEMINI_API_KEY` (required)
- `GEMINI_MODEL` (optional, default: gemini-1.5-flash)
- `DUFFEL_API_TOKEN` (required)
- `DUFFEL_BASE_URL` (optional, default: https://api.duffel.com)
- `DUFFEL_API_VERSION` (optional, default: v2)

## API Endpoints

- `GET /health` - health check
- `GET /travel/live-status` - verifies which live providers are configured
- `POST /travel/plan` - generates itinerary from live APIs (flights from Duffel)

## Demo Request

```json
{
  "origin_iata": "BLR",
  "destination_iata": "DXB",
  "departure_date": "2026-09-10",
  "return_date": "2026-09-15",
  "adults": 1,
  "budget_currency": "USD",
  "budget_amount": 1200,
  "traveler_preferences": "Cultural attractions, local food, and centrally located hotel"
}
```

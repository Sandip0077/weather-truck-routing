# Weather-Aware Truck Routing

Weather-Aware Truck Routing compares three truck routes against forecast weather at each truck ETA and recommends the safest option before the fastest one. [Live demo](https://weather-truck-routing1.netlify.app/) · [Backend API](https://weather-truck-routing-9av8.onrender.com/api/health) · Loom walkthrough: pending recording · Screenshot: pending capture.

## How it works

1. Mapbox Directions returns three routes. A deterministic fallback supports local development without a token.
2. The backend adds origin, destination, and interval checkpoints, then calculates a truck-adjusted ETA for each checkpoint.
3. Open-Meteo weather is sampled and interpolated at each checkpoint ETA.
4. Wind, rain, snow, and load weight produce a checkpoint risk from Low to No Travel.
5. Routes are ranked by risk and duration. The API returns the recommendation, route details, and a 48-hour corridor heatmap.

## Risk rules

| Condition | Low | Moderate | High | Severe | No Travel |
| --- | --- | --- | --- | --- | --- |
| Wind mph | <25 | 25–<35 | 35–<45 | 45–<55 | ≥55 |
| Rain in/hr | <0.10 | 0.10–<0.25 | 0.25–<0.50 | 0.50–1.00 | >1.00 |
| Snow in/hr | <0.5 | 0.5–<1.0 | 1.0–<2.0 | 2.0–3.0 | >3.0 |

- Wind at or above 55 mph is No Travel for every load.
- Wind from 45 to under 55 mph with load over 30,000 lb is No Travel.
- Wind from 35 to under 45 mph with load over 40,000 lb is at least Severe.

## Recommendation logic

Routes with No Travel mileage rank last. Remaining routes rank by fewest Severe miles, fewest High miles, lowest mile-weighted average risk, then shortest duration. Severe and High mileage within 3 miles, and average risk within 0.05, are ties that fall through to the next criterion.

## Assumptions and decisions

- Checkpoints include both endpoints and occur every 10, 25, or 50 miles.
- A 0.9 truck speed factor adjusts routing durations.
- `wind_speed_10m` drives risk. Gusts are displayed only.
- Departures and checkpoint ETAs outside the Open-Meteo forecast horizon return HTTP 400.
- Heatmap points use the same risk engine and load weight as checkpoints. Each point contains 49 hourly scores for the next 48 hours.

## Architecture

```text
backend/
  api/        Request validation, geocoding, HTTP responses, analysis orchestration
  risk/       Threshold config, pure risk calculation, aggregation, recommendation
  routing/    Route providers, geometry, checkpoint interpolation, ETA calculation
  weather/    Open-Meteo client, batching, cache, retry, interpolation
  tests/      Risk boundary and recommendation tests
frontend/src/
  components/ Location input, route cards, timeline, checkpoint drawer
  MapCanvas   MapLibre sources, layers, controls, and map updates
  App         Form state and API coordination
```

## Run locally

Create environment files from the examples. Set `MAPBOX_TOKEN` in the root `.env` for live US geocoding and road routes. Without it, the local fallback is used.

```bash
cp .env.example .env
cp frontend/.env.example frontend/.env

cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
set -a && source ../.env && set +a
.venv/bin/python manage.py runserver
```

In another terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173`.

## Tests

```bash
make test
```

## Limitations and what I'd do next

- Open-Meteo can rate-limit large analyses. Production should use Redis and a weather provider with an SLA.
- The fallback route generator is not road-legal navigation.
- Truck restrictions, road closures, traffic, rest stops, and driver breaks are not modeled.
- A production release should use truck-specific routing and persisted analysis history.
- Add the Loom link and a hosted screenshot before final submission.

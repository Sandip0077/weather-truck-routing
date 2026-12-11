# Weather-Aware Truck Routing

This app compares three truck routes using forecast weather at each truck ETA. It ranks routes by safety before travel time. Live demo: not deployed. Loom: not recorded. Screenshot: not included.

## How it works

1. Mapbox Directions returns three routes. A deterministic local fallback is used without a Mapbox token.
2. The backend places checkpoints at the selected interval and calculates a truck-adjusted ETA for each one.
3. Open-Meteo weather is sampled at each checkpoint ETA and interpolated between hourly values.
4. Wind, rain, snow, and load weight produce a risk level from Low to No Travel.
5. Routes are ranked and the UI shows the recommendation, route risk, checkpoints, and a 48-hour corridor heatmap.

## Risk rules

| Condition | Low | Moderate | High | Severe | No Travel |
| --- | --- | --- | --- | --- | --- |
| Wind mph | <25 | 25–<35 | 35–<45 | 45–<55 | ≥55 |
| Rain in/hr | <0.10 | 0.10–<0.25 | 0.25–<0.50 | 0.50–1.00 | >1.00 |
| Snow in/hr | <0.5 | 0.5–<1.0 | 1.0–<2.0 | 2.0–3.0 | >3.0 |

- Wind ≥55 mph is No Travel for every load.
- Wind 45–<55 mph with a load over 30,000 lb is No Travel.
- Wind 35–<45 mph with a load over 40,000 lb is at least Severe.

## Recommendation logic

Routes with any No Travel mileage rank last. The remaining order is: fewest Severe miles, fewest High miles, lowest mile-weighted average risk, then shortest duration. Severe and High mileage within 3 miles and average risk within 0.05 are treated as ties.

## Assumptions and decisions

- Boundaries follow the table exactly: rain and snow include their upper Severe boundary; wind does not.
- A truck speed factor of 0.9 adjusts passenger-car route durations.
- `wind_speed_10m` drives risk. Gusts are shown but do not drive classification.
- Departures and ETAs outside Open-Meteo's forecast horizon return HTTP 400.
- Heatmap scores use the same risk engine and load weight as route checkpoints. They are cached by coordinate rounded to 0.1° and forecast hour.

## Architecture

```text
backend/
  api/        HTTP validation, geocoding, analysis orchestration
  risk/       Threshold config, pure risk functions, aggregation, ranking
  routing/    Geometry, ETA calculation, Mapbox and fallback route providers
  weather/    Open-Meteo batching, retry, cache, interpolation
  tests/      Risk and recommendation tests
frontend/src/
  components/ Form fields, route cards, forecast controls, checkpoint drawer
  MapCanvas   MapLibre sources and layers
  App         Screen state and API coordination
```

## Run locally

```bash
cp .env.example .env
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

Open `http://localhost:5173`. Set `MAPBOX_TOKEN` in `.env` for live US geocoding and road routes. The fallback is for local development only.

## Tests

```bash
make test
```

## Limitations and next steps

- The public Open-Meteo endpoint can rate-limit large analyses; production needs a paid weather provider or a shared cache.
- The fallback routes are corridor approximations, not road-legal truck routes.
- The app has no truck restrictions, road closures, or traffic-aware ETAs.
- Deploy with Redis for cache/rate limiting and production map tiles.
- Add a hosted URL, Loom walkthrough, and product screenshot before submission.

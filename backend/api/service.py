from __future__ import annotations

from datetime import timedelta
from math import cos, radians

from django.conf import settings

from risk.aggregate import route_metrics
from risk.engine import checkpoint_risk
from risk.recommend import rank_routes
from routing.eta import checkpoint_etas
from routing.geometry import checkpoints
from routing.service import get_routes
from weather.client import weather_at

MAX_HEATMAP_POINTS = 180


def _checkpoint_payload(
    route: dict, departure, interval: int, load_lb: float
) -> list[dict]:
    points = checkpoints(route["geometry"], interval)
    miles = [p[0] for p in points]
    etas = checkpoint_etas(
        departure,
        miles,
        route["distance_mi"],
        route["duration_seconds"],
        settings.TRUCK_SPEED_FACTOR,
        route.get("steps"),
    )
    observed = weather_at(
        [(coord[0], coord[1], eta) for (_, coord), eta in zip(points, etas)]
    )
    output = []
    for (mile, coordinate), eta, weather in zip(points, etas, observed):
        risk = checkpoint_risk(
            weather["wind_mph"], weather["rain_in_hr"], weather["snow_in_hr"], load_lb
        )
        output.append(
            {
                "mile": round(mile, 1),
                "coordinates": list(coordinate),
                "eta": eta.isoformat(),
                **{k: round(v, 3) for k, v in weather.items()},
                "level": int(risk.level),
                "factor": risk.factor,
                "load_escalated": risk.load_escalated,
            }
        )
    return output


def _heatmap(routes: list[dict], departure, interval: int, load: float) -> list[dict]:
    # Corridor samples follow every route. Lateral offsets are small degree approximations of +/-15 miles.
    samples: list[tuple[float, float]] = []
    for route in routes:
        corridor = checkpoints(route["geometry"], interval)
        for i, (_, (lon, lat)) in enumerate(corridor):
            before = corridor[max(i - 1, 0)][1]
            after = corridor[min(i + 1, len(corridor) - 1)][1]
            dx, dy = after[0] - before[0], after[1] - before[1]
            magnitude = max((dx * dx + dy * dy) ** 0.5, 0.00001)
            # +/-15 miles, perpendicular to the local route bearing (longitude scaled by latitude).
            px, py = -dy / magnitude, dx / magnitude
            for lateral in (-0.217, 0, 0.217):
                samples.append(
                    (
                        lon + px * lateral / max(0.1, cos(radians(lat))),
                        lat + py * lateral,
                    )
                )
    # Heatmap points are visual interpolation seeds. Long-haul routes can
    # otherwise create thousands of Open-Meteo locations and exceed the public
    # provider's rate limit. Normal trips are unaffected.
    if len(samples) > MAX_HEATMAP_POINTS:
        stride = len(samples) / MAX_HEATMAP_POINTS
        samples = [
            samples[round(index * stride)] for index in range(MAX_HEATMAP_POINTS)
        ]
    times = [departure + timedelta(hours=h) for h in range(49)]
    weather = weather_at([(lon, lat, time) for lon, lat in samples for time in times])
    features = []
    position = 0
    for lon, lat in samples:
        props = {}
        for hour in range(49):
            row = weather[position]
            position += 1
            props[f"r{hour}"] = int(
                checkpoint_risk(
                    row["wind_mph"], row["rain_in_hr"], row["snow_in_hr"], load
                ).level
            )
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [lon, lat]},
                "properties": props,
            }
        )
    return features


def analyze(payload: dict) -> dict:
    origin = payload["origin"]
    dest = payload["destination"]
    departure = payload["departure_iso"]
    routes = get_routes(
        (origin["longitude"], origin["latitude"]), (dest["longitude"], dest["latitude"])
    )
    normalized = []
    for route in routes:
        route["checkpoints"] = _checkpoint_payload(
            route, departure, payload["interval_mi"], payload["load_lb"]
        )
        route["metrics"] = route_metrics(route["checkpoints"], route["distance_mi"])
        route["duration"] = route["duration_seconds"]
        route["arrival_eta"] = (
            departure
            + timedelta(seconds=route["duration_seconds"] / settings.TRUCK_SPEED_FACTOR)
        ).isoformat()
        route["geometry"] = [list(p) for p in route["geometry"]]
        normalized.append(route)
    recommended, reasons, all_blocked = rank_routes(normalized)
    return {
        "routes": normalized,
        "recommended_route_id": recommended,
        "reasons": reasons,
        "all_routes_blocked": all_blocked,
        "heatmap": {
            "type": "FeatureCollection",
            "features": _heatmap(
                normalized, departure, payload["interval_mi"], payload["load_lb"]
            ),
        },
    }

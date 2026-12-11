from risk.config import RiskLevel


def route_metrics(checkpoints: list[dict], distance_mi: float) -> dict:
    miles = {level.name.lower(): 0.0 for level in RiskLevel}
    weighted = 0.0
    for i, point in enumerate(checkpoints):
        previous = checkpoints[i - 1]["mile"] if i else 0
        next_ = checkpoints[i + 1]["mile"] if i < len(checkpoints) - 1 else distance_mi
        owned = (next_ - previous) / 2
        name = RiskLevel(point["level"]).name.lower()
        miles[name] += owned
        weighted += owned * point["level"]
    return {
        "miles_by_level": {k: round(v, 2) for k, v in miles.items()},
        "no_travel_miles": round(miles["no_travel"], 2),
        "severe_miles": round(miles["severe"], 2),
        "high_miles": round(miles["high"], 2),
        "avg_risk": round(weighted / distance_mi, 3) if distance_mi else 0,
    }

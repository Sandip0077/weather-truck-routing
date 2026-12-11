from functools import cmp_to_key

from risk.config import RISK


def _cmp(a: float, b: float, tolerance: float) -> int:
    return -1 if a < b - tolerance else 1 if a > b + tolerance else 0


def rank_routes(routes: list[dict]) -> tuple[str | None, list[str], bool]:
    def compare(left: dict, right: dict) -> int:
        a, b = left["metrics"], right["metrics"]
        if bool(a["no_travel_miles"]) != bool(b["no_travel_miles"]):
            return 1 if a["no_travel_miles"] else -1
        for name, tolerance in (
            ("severe_miles", RISK.near_tie_miles),
            ("high_miles", RISK.near_tie_miles),
            ("avg_risk", RISK.near_tie_avg_risk),
        ):
            result = _cmp(a[name], b[name], tolerance)
            if result:
                return result
        return _cmp(left["duration_seconds"], right["duration_seconds"], 0)

    ordered = sorted(routes, key=cmp_to_key(compare))
    blocked = all(route["metrics"]["no_travel_miles"] > 0 for route in routes)
    if blocked:
        return None, ["No safe route is available; consider delaying departure."], True
    chosen = next(
        route for route in ordered if route["metrics"]["no_travel_miles"] == 0
    )
    others = [r for r in routes if r["id"] != chosen["id"]]
    severe = chosen["metrics"]["severe_miles"]
    comparison = [r["metrics"]["severe_miles"] for r in others]
    reason = (
        f"{severe:.0f} Severe miles vs "
        + " and ".join(f"{v:.0f}" for v in comparison)
        + " on alternatives"
    )
    fastest = min(r["duration_seconds"] for r in routes)
    slower = round((chosen["duration_seconds"] - fastest) / 60)
    if slower > 0:
        reason += f"; {slower} min slower than fastest"
    return chosen["id"], [reason], False

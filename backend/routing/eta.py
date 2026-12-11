from datetime import datetime, timedelta


def checkpoint_etas(
    departure: datetime,
    checkpoint_miles: list[float],
    total_miles: float,
    route_duration_seconds: float,
    truck_speed_factor: float,
    steps: list[dict] | None = None,
) -> list[datetime]:
    """Map checkpoints to routing step durations, then slow them for truck operation."""
    if not steps:
        return [
            departure
            + timedelta(
                seconds=route_duration_seconds
                / truck_speed_factor
                * (m / total_miles if total_miles else 0)
            )
            for m in checkpoint_miles
        ]
    distance_scale = (
        total_miles / sum(float(s["distance_mi"]) for s in steps)
        if sum(float(s["distance_mi"]) for s in steps)
        else 1
    )
    ends: list[tuple[float, float]] = []
    miles = seconds = 0.0
    for step in steps:
        miles += float(step["distance_mi"]) * distance_scale
        seconds += float(step["duration_seconds"])
        ends.append((miles, seconds))
    output = []
    for mile in checkpoint_miles:
        prior_miles = prior_seconds = 0.0
        for end_miles, end_seconds in ends:
            if mile <= end_miles:
                fraction = (
                    (mile - prior_miles) / (end_miles - prior_miles)
                    if end_miles > prior_miles
                    else 0
                )
                output.append(
                    departure
                    + timedelta(
                        seconds=(
                            prior_seconds + fraction * (end_seconds - prior_seconds)
                        )
                        / truck_speed_factor
                    )
                )
                break
            prior_miles, prior_seconds = end_miles, end_seconds
        else:
            output.append(
                departure
                + timedelta(seconds=route_duration_seconds / truck_speed_factor)
            )
    return output

from routing.geometry import cumulative_miles


class ViaWaypointAlternativeProvider:
    """Offline fallback: three slight, deterministic corridor alternatives."""

    def routes(
        self, origin: tuple[float, float], destination: tuple[float, float]
    ) -> list[dict]:
        ox, oy = origin
        dx, dy = destination
        vx, vy = dx - ox, dy - oy
        length = max((vx * vx + vy * vy) ** 0.5, 0.01)
        px, py = -vy / length, vx / length
        routes = []
        for index, offset in enumerate((0.0, 0.42, -0.42)):
            mid = ((ox + dx) / 2 + px * offset, (oy + dy) / 2 + py * offset)
            geometry = [origin, mid, destination]
            miles = cumulative_miles(geometry)[-1]
            duration = miles / 55 * 3600
            routes.append(
                {
                    "id": f"route-{chr(97+index)}",
                    "geometry": geometry,
                    "distance_mi": miles,
                    "duration_seconds": duration,
                    "steps": [
                        {"distance_mi": miles / 2, "duration_seconds": duration / 2},
                        {"distance_mi": miles / 2, "duration_seconds": duration / 2},
                    ],
                }
            )
        return routes

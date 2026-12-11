import requests
from django.conf import settings

from routing.geometry import cumulative_miles, decode_polyline


class MapboxRoutingProvider:
    def routes(
        self, origin: tuple[float, float], destination: tuple[float, float]
    ) -> list[dict]:
        if not settings.MAPBOX_TOKEN:
            raise RuntimeError("MAPBOX_TOKEN is not configured")
        coordinates = f"{origin[0]},{origin[1]};{destination[0]},{destination[1]}"
        response = requests.get(
            f"https://api.mapbox.com/directions/v5/mapbox/driving/{coordinates}",
            params={
                "alternatives": "true",
                "geometries": "polyline6",
                "steps": "true",
                "access_token": settings.MAPBOX_TOKEN,
            },
            timeout=(3, 12),
        )
        response.raise_for_status()
        result = []
        for i, route in enumerate(response.json().get("routes", [])[:3]):
            geometry = decode_polyline(route["geometry"], 6)
            steps = [
                step for leg in route.get("legs", []) for step in leg.get("steps", [])
            ]
            result.append(
                {
                    "id": f"route-{chr(97+i)}",
                    "geometry": geometry,
                    "distance_mi": cumulative_miles(geometry)[-1],
                    "duration_seconds": route["duration"],
                    "steps": [
                        {
                            "distance_mi": step["distance"] / 1609.344,
                            "duration_seconds": step["duration"],
                        }
                        for step in steps
                    ],
                }
            )
        return result

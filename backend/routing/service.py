import logging

import requests
from django.conf import settings

from routing.providers.fallback import ViaWaypointAlternativeProvider
from routing.providers.mapbox import MapboxRoutingProvider

logger = logging.getLogger(__name__)


def get_routes(
    origin: tuple[float, float], destination: tuple[float, float]
) -> list[dict]:
    if settings.MAPBOX_TOKEN:
        try:
            routes = MapboxRoutingProvider().routes(origin, destination)
            if len(routes) >= 3:
                return routes[:3]
        except (requests.RequestException, KeyError, ValueError) as exc:
            logger.warning(
                "mapbox directions unavailable; using fallback", exc_info=exc
            )
    return ViaWaypointAlternativeProvider().routes(origin, destination)

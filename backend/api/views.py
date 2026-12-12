import logging

import requests
from django.core.cache import cache
from rest_framework.decorators import api_view
from rest_framework.response import Response

from api.geocode import search
from api.serializers import AnalyzeSerializer
from api.service import analyze
from weather.client import ForecastHorizonError, WeatherProviderError

logger = logging.getLogger(__name__)


def error(message: str, code: str, http_status: int):
    return Response({"error": {"code": code, "message": message}}, status=http_status)


@api_view(["GET", "HEAD"])
def health(request):
    return Response({"status": "ok"})


@api_view(["GET"])
def geocode(request):
    q = request.query_params.get("q", "").strip()
    if len(q) < 2:
        return error("q must have at least 2 characters.", "validation_error", 400)
    try:
        return Response({"results": search(q)})
    except requests.RequestException:
        return error("Geocoding is unavailable.", "provider_error", 503)


@api_view(["POST"])
def analyze_route(request):
    # Lightweight per-client limiter: 12 analyses/minute without coupling to a database.
    key = f"analyze:{request.META.get('REMOTE_ADDR','unknown')}"
    count = cache.get(key, 0)
    if count >= 12:
        return error(
            "Too many analyses. Please retry in a minute.", "rate_limited", 429
        )
    cache.set(key, count + 1, 60)
    serializer = AnalyzeSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {
                "error": {
                    "code": "validation_error",
                    "message": "Invalid request.",
                    "details": serializer.errors,
                }
            },
            status=400,
        )
    try:
        return Response(analyze(serializer.validated_data))
    except ForecastHorizonError as exc:
        return error(str(exc), "outside_forecast_window", 400)
    except WeatherProviderError as exc:
        return error(str(exc), "weather_provider_busy", 503)
    except Exception:
        logger.exception("route analysis failed")
        return error(
            "Weather analysis is temporarily unavailable.", "analysis_error", 503
        )

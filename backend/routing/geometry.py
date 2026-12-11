"""Geometry primitives use (longitude, latitude) coordinates."""

from __future__ import annotations

from itertools import pairwise
from math import asin, cos, radians, sin, sqrt

EARTH_MILES = 3958.7613


def haversine_mi(a: tuple[float, float], b: tuple[float, float]) -> float:
    lon1, lat1, lon2, lat2 = map(radians, (*a, *b))
    h = (
        sin((lat2 - lat1) / 2) ** 2
        + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * EARTH_MILES * asin(sqrt(h))


def cumulative_miles(points: list[tuple[float, float]]) -> list[float]:
    result = [0.0]
    for a, b in pairwise(points):
        result.append(result[-1] + haversine_mi(a, b))
    return result


def point_at_distance(
    points: list[tuple[float, float]], cumulative: list[float], mile: float
) -> tuple[float, float]:
    if mile <= 0:
        return points[0]
    if mile >= cumulative[-1]:
        return points[-1]
    for i in range(1, len(cumulative)):
        if cumulative[i] >= mile:
            span = cumulative[i] - cumulative[i - 1]
            f = 0 if span == 0 else (mile - cumulative[i - 1]) / span
            a, b = points[i - 1], points[i]
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
    return points[-1]


def decode_polyline(encoded: str, precision: int = 5) -> list[tuple[float, float]]:
    coords: list[tuple[float, float]] = []
    lat = lng = index = 0
    factor = 10**precision
    while index < len(encoded):
        values = []
        for _ in range(2):
            shift = result = 0
            while True:
                byte = ord(encoded[index]) - 63
                index += 1
                result |= (byte & 0x1F) << shift
                shift += 5
                if byte < 0x20:
                    break
            values.append(~(result >> 1) if result & 1 else result >> 1)
        lat += values[0]
        lng += values[1]
        coords.append((lng / factor, lat / factor))
    return coords


def checkpoints(
    points: list[tuple[float, float]], interval_mi: int
) -> list[tuple[float, tuple[float, float]]]:
    cumul = cumulative_miles(points)
    total = cumul[-1]
    distances = [0.0]
    d = float(interval_mi)
    while d < total:
        distances.append(d)
        d += interval_mi
    if total > 0:
        distances.append(total)
    return [(d, point_at_distance(points, cumul, d)) for d in distances]

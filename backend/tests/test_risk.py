import pytest

from risk.engine import checkpoint_risk, classify_rain, classify_snow, classify_wind
from risk.recommend import rank_routes


@pytest.mark.parametrize(
    ("value", "expected"),
    [(24.9, 0), (25, 1), (34.9, 1), (35, 2), (44.9, 2), (45, 3), (54.9, 3), (55, 4)],
)
def test_wind_risk_at_each_boundary(value, expected):
    assert classify_wind(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (0.09, 0),
        (0.10, 1),
        (0.249, 1),
        (0.25, 2),
        (0.499, 2),
        (0.5, 3),
        (1.0, 3),
        (1.01, 4),
    ],
)
def test_rain_risk_at_each_boundary(value, expected):
    assert classify_rain(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [(0.49, 0), (0.5, 1), (0.99, 1), (1, 2), (1.99, 2), (2, 3), (3, 3), (3.01, 4)],
)
def test_snow_risk_at_each_boundary(value, expected):
    assert classify_snow(value) == expected


@pytest.mark.parametrize(
    ("wind", "load", "expected", "escalated"),
    [
        (55, 0, 4, False),
        (45, 30000, 3, False),
        (45, 30001, 4, True),
        (35, 40000, 2, False),
        (35, 40001, 3, True),
    ],
)
def test_load_escalation_at_each_boundary(wind, load, expected, escalated):
    got = checkpoint_risk(wind, 0, 0, load)
    assert got.level == expected and got.load_escalated is escalated


def make_route(route_id, *, no_travel=0, severe=0, high=0, average=0, duration=3600):
    return {
        "id": route_id,
        "duration_seconds": duration,
        "metrics": {
            "no_travel_miles": no_travel,
            "severe_miles": severe,
            "high_miles": high,
            "avg_risk": average,
        },
    }


def test_recommendation_prefers_fewer_severe_miles_before_duration():
    routes = [
        make_route("fast", severe=4, duration=3_000),
        make_route("safe", severe=0, duration=4_000),
        make_route("riskier", severe=8, duration=3_200),
    ]

    route_id, _, all_blocked = rank_routes(routes)

    assert route_id == "safe"
    assert all_blocked is False


def test_recommendation_uses_duration_when_risk_is_within_tolerance():
    routes = [
        make_route("slower", severe=2, high=4, average=1.2, duration=4_000),
        make_route("faster", severe=4, high=6, average=1.24, duration=3_000),
        make_route("riskier", severe=7, high=10, average=1.6, duration=3_100),
    ]

    route_id, _, all_blocked = rank_routes(routes)

    assert route_id == "faster"
    assert all_blocked is False


def test_recommendation_returns_no_safe_route_when_every_route_is_blocked():
    route_id, reasons, all_blocked = rank_routes(
        [
            make_route("a", no_travel=1),
            make_route("b", no_travel=2),
            make_route("c", no_travel=3),
        ]
    )

    assert route_id is None
    assert all_blocked is True
    assert reasons == ["No safe route is available; consider delaying departure."]

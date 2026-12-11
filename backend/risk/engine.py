from typing import NamedTuple

from risk.config import RISK, RiskLevel


class CheckpointRisk(NamedTuple):
    level: RiskLevel
    factor: str
    load_escalated: bool


def _classify(
    value: float,
    thresholds: tuple[float, float, float, float],
    inclusive_severe: bool = False,
) -> RiskLevel:
    if value < thresholds[0]:
        return RiskLevel.LOW
    if value < thresholds[1]:
        return RiskLevel.MODERATE
    if value < thresholds[2]:
        return RiskLevel.HIGH
    # Rain/snow upper severe boundary is inclusive; wind's is not.
    if value <= thresholds[3] if inclusive_severe else value < thresholds[3]:
        return RiskLevel.SEVERE
    return RiskLevel.NO_TRAVEL


def classify_wind(mph: float) -> RiskLevel:
    return _classify(mph, RISK.wind_mph)


def classify_rain(in_hr: float) -> RiskLevel:
    return _classify(in_hr, RISK.rain_in_hr, True)


def classify_snow(in_hr: float) -> RiskLevel:
    return _classify(in_hr, RISK.snow_in_hr, True)


def load_escalation(
    wind_mph: float, load_lb: float, level: RiskLevel
) -> tuple[RiskLevel, bool]:
    if wind_mph >= 55:
        return RiskLevel.NO_TRAVEL, level != RiskLevel.NO_TRAVEL
    if 45 <= wind_mph < 55 and load_lb > RISK.heavy_load_lb:
        return RiskLevel.NO_TRAVEL, level != RiskLevel.NO_TRAVEL
    if (
        35 <= wind_mph < 45
        and load_lb > RISK.very_heavy_load_lb
        and level < RiskLevel.SEVERE
    ):
        return RiskLevel.SEVERE, True
    return level, False


def checkpoint_risk(
    wind_mph: float, rain_in_hr: float, snow_in_hr: float, load_lb: float
) -> CheckpointRisk:
    candidates = {
        "wind": classify_wind(wind_mph),
        "rain": classify_rain(rain_in_hr),
        "snow": classify_snow(snow_in_hr),
    }
    factor, level = max(
        candidates.items(),
        key=lambda item: (item[1], {"wind": 3, "rain": 2, "snow": 1}[item[0]]),
    )
    level, escalated = load_escalation(wind_mph, load_lb, level)
    return CheckpointRisk(level, "load / wind" if escalated else factor, escalated)

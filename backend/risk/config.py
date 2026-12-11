from dataclasses import dataclass
from enum import IntEnum


class RiskLevel(IntEnum):
    LOW = 0
    MODERATE = 1
    HIGH = 2
    SEVERE = 3
    NO_TRAVEL = 4


@dataclass(frozen=True)
class RiskConfig:
    wind_mph: tuple[float, float, float, float] = (25, 35, 45, 55)
    rain_in_hr: tuple[float, float, float, float] = (0.10, 0.25, 0.50, 1.00)
    snow_in_hr: tuple[float, float, float, float] = (0.5, 1.0, 2.0, 3.0)
    heavy_load_lb: int = 30_000
    very_heavy_load_lb: int = 40_000
    near_tie_miles: float = 3.0
    near_tie_avg_risk: float = 0.05


RISK = RiskConfig()

"""What a room keeps from the panel: its saved thresholds, its openings, and the few formulas several modules share.

The thresholds of 3.x are still read from the saved rooms (going back to 3.x finds them as they were); the 4.0 levels
do not use them (engine/level.py), only the room's humidity, its ventilation and the « Bilan » page do.
"""
from dataclasses import asdict, dataclass, fields
import math
from typing import Mapping

EXPOSURES = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SO": 225, "O": 270, "NO": 315}
KINDS = ("window", "french", "skylight", "door")
# The kinds of heating a room may declare: convector, radiant panel, radiator with a core, floor, wood stove, pellet
# stove, heat pump.
HEATER_KINDS = ("radiator", "radiant", "inertia", "floor", "stove", "pellet", "ac")


@dataclass(frozen=True)
class Settings:
    minimum: float = 20
    maximum: float = 24
    humidity_high: float = 62
    humidity_low: float = 40
    co2_potential: float = 1000
    co2_action: float = 1200
    co2_urgent: float = 1600
    temperature_hysteresis: float = 0.5
    co2_hysteresis: float = 100
    humidity_hysteresis: float = 3
    cooling_delta: float = 1.5
    drying_delta: float = 1.5
    # Many sensors only send a value when it changes: three hours of silence is still a valid reading.
    max_age_seconds: float = 10800
    gust_max: float = 45
    frost: float = 1.0
    sun_facade: float = 250
    pm25_action: float = 25
    illuminance_low: float = 100
    summer_maximum: float = 26
    heating_tolerance: float = 1.0

    def __post_init__(self) -> None:
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
               for v in asdict(self).values()):
            raise ValueError("finite_settings_required")
        if not (5 <= self.minimum < self.maximum <= 40):
            raise ValueError("invalid_temperature_range")
        if not (0 <= self.co2_potential < self.co2_action < self.co2_urgent <= 100000):
            raise ValueError("invalid_co2_thresholds")
        if not (0 <= self.humidity_low < self.humidity_high <= 100):
            raise ValueError("invalid_humidity_threshold")
        if not (0 <= self.temperature_hysteresis < (self.maximum - self.minimum) / 2):
            raise ValueError("invalid_temperature_hysteresis")
        if not (0 <= self.co2_hysteresis < self.co2_action - self.co2_potential):
            raise ValueError("invalid_co2_hysteresis")
        if not (0 <= self.humidity_hysteresis < self.humidity_high):
            raise ValueError("invalid_humidity_hysteresis")
        if min(self.cooling_delta, self.drying_delta, self.max_age_seconds, self.gust_max, self.sun_facade, self.pm25_action, self.illuminance_low) <= 0:
            raise ValueError("positive_settings_required")
        if not -30 <= self.frost <= 15:
            raise ValueError("invalid_frost_threshold")
        if not self.minimum < self.summer_maximum <= 40:
            raise ValueError("invalid_summer_maximum")
        if not 0 <= self.heating_tolerance <= 5:
            raise ValueError("invalid_heating_tolerance")


@dataclass(frozen=True)
class Opening:
    """What the person declared about one opening; nothing is guessed from its name."""
    exposure: str | None = None
    kind: str = "window"
    sheltered: bool = False
    azimuth: float | None = None

    @classmethod
    def of(cls, meta: Mapping, **defaults) -> "Opening":
        """An opening from what the panel saved for it (configuration.py); the settings read elsewhere are left out
        (issue 105: unknown here, they made every update of the room fail)."""
        known = {f.name for f in fields(cls)}
        return cls(**{**defaults, **{k: v for k, v in (meta or {}).items() if k in known}})

    @property
    def facing(self) -> float | None:
        """The bearing it faces, in degrees: the exact angle when known, else its side."""
        return float(self.azimuth) if self.azimuth is not None else EXPOSURES.get(self.exposure)


def absolute_humidity(t: float | None, rh: float | None) -> float | None:
    """Water in the air, g/m³."""
    if t is None or rh is None:
        return None
    return 6.112 * math.exp(17.67 * t / (t + 243.5)) * rh * 2.1674 / (273.15 + t)


# The room's humidity as a state, for « Humidité » and « VMC conseillée »; the comfort level has its own limits (engine/level.py).
HUMIDITY = ("normal", "slightly_humid", "humid", "very_humid", "slightly_dry", "dry", "very_dry")


def humidity_label(value: float | None, settings: Settings) -> str | None:
    if value is None:
        return None
    wet = value > settings.humidity_high
    distance = max(settings.humidity_low - value, value - settings.humidity_high, 0)
    if distance == 0:
        return "normal"
    return ("slightly_" if distance <= 3 else "" if distance <= 10 else "very_") + ("humid" if wet else "dry")

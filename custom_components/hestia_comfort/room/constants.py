"""What the room's coordinator and its parts share."""
from typing import Final

STATE_KINDS: Final = ("window", "heating", "rain", "pollution", "purifier", "ventilation")
# Measures that move all the time (a CO₂ every few seconds): their changes are grouped, one refresh at most per
# MEASURE_COOLDOWN (30 s since PLAN-OPTIMISATION.md point 7); a window or the heating is shown within a second.
MEASURES: Final = frozenset({"indoor_temperature", "outdoor_temperature", "indoor_humidity", "outdoor_humidity", "co2", "pm25", "voc",
                             "wind_gust", "wind_bearing"})
MEASURE_COOLDOWN: Final = 30.0
# What belongs to an air shared by rooms open onto each other: a room without its own reads its partner's.
SHARED_SOURCES: Final = ("heating", "heating_indicator", "co2", "voc", "pm25", "purifier", "ventilation", "ventilation_boost")
# What a room's calculation reads: an unselected source is not read, never guessed.
READ: Final = ("indoor_temperature", "outdoor_temperature", "indoor_humidity", "outdoor_humidity", "co2", "pm25", "voc", "purifier",
               "ventilation", "ventilation_boost", "rain", "pollution", "heating", "wind_gust", "wind_bearing")

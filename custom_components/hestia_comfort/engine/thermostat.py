"""What a thermostat says of the room, besides its measure: Versatile Thermostat, recognised by its platform, never by
its name; and whether someone (or a schedule) turned the heating down on purpose."""
import re

PLATFORM = "versatile_thermostat"
NAME = "Versatile Thermostat"

# Presets that keep a room low on purpose, by the start of their words (« eco », « eco_away », « Frost Guard »).
LOW_PRESETS = ("eco", "away", "frost", "sleep")
# A set point this low is a choice too, whatever the preset says (°C).
LOW_SET_POINT = 18.0
NOT_HEATING = ("off", "cool", "dry", "fan_only", "unavailable", "unknown")


def lowered(mode: str | None, attributes: dict, fahrenheit: bool = False) -> bool:
    """The heating is on and kept low on purpose. Off says nothing: a heating that is off is not a choice of 17 °C."""
    if mode is None or mode in NOT_HEATING:
        return False
    if any(word.startswith(LOW_PRESETS) for word in re.split(r"[^a-z]+", str(attributes.get("preset_mode") or "").lower())):
        return True
    asked = attributes.get("temperature")
    if not isinstance(asked, (int, float)) or isinstance(asked, bool):
        return False
    return ((asked - 32) * 5 / 9 if fahrenheit else asked) <= LOW_SET_POINT

"""What explains a room that is not comfortable: its heating kept low, nobody there.

The level never moves for it (engine/level.py): 17 °C by day is not comfortable, wanted or not. The mark sits beside the
level, and only when it explains it. Nothing known of the thermostat nor of the presence: no mark.
"""
import re

from .i18n import N_
from .level import COLD
from .words import both

# Presets that keep a room low on purpose, by the start of one of their words (« eco », « eco_away », « Frost Guard »).
PRESETS = (("frost", N_("hors gel")), ("away", N_("absent")), ("eco", N_("éco")), ("sleep", N_("mode nuit")))
NOT_HEATING = ("off", "cool", "dry", "fan_only", "unavailable", "unknown")


def heating(mode: str | None, attributes: dict, asleep: bool, fahrenheit: bool = False) -> dict | None:
    """The thermostat asks for less than a comfortable temperature: by its preset, else by its set point."""
    if mode is None or mode in NOT_HEATING:
        return None
    words = re.split(r"[^a-z]+", str(attributes.get("preset_mode") or "").lower())
    for start, name in PRESETS:
        if any(w.startswith(start) for w in words):
            return {"key": "heating", "text": both(name)}
    asked = attributes.get("temperature")
    if not isinstance(asked, (int, float)) or isinstance(asked, bool):
        return None
    asked = round((asked - 32) * 5 / 9 if fahrenheit else asked, 1)
    return {"key": "heating", "text": both(N_("réglé à {t} °C"), t=float(asked))} if asked < COLD[asleep][0] else None


def marks(level: dict, low: dict | None, nobody: bool) -> list[dict]:
    """The marks to show beside this level (level.judge)."""
    if not level["level"]:
        return []
    return [*([low] if low and level["cause"] == "cold" else []), *([{"key": "nobody", "text": both(N_("personne"))}] if nobody else [])]

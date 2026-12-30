"""The interface Hestia Confort publishes for the other Hestia-FB bricks (version 1).

Other bricks read `hass.data["hestia_comfort_api"]` and check `version` before using it. It only grows
compatibly within a major version. `twin` and `gestures` described the 3.x engine: they still answer, with nothing to say.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Final, TypedDict

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .configuration import DATA_CONFIG, get_configuration
from .const import DOMAIN

API_KEY: Final = "hestia_comfort_api"
API_VERSION: Final = 1


class Room(TypedDict):
    """A room followed: its Home Assistant area, and the rooms sharing its air (their entry_id)."""
    entry_id: str
    title: str
    area_id: str | None
    volume: list[str]


class HestiaComfortApi:
    version = API_VERSION

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass

    def _loaded(self) -> list[ConfigEntry]:
        return [e for e in self.hass.config_entries.async_entries(DOMAIN)
                if not e.data.get("home") and getattr(e.state, "value", e.state) == "loaded" and getattr(e, "runtime_data", None)]

    def rooms(self) -> list[Room]:
        """The rooms followed, with their Home Assistant area and the rooms sharing their air."""
        return [{"entry_id": e.entry_id, "title": e.title, "area_id": e.runtime_data.config.get("area_id"),
                 "volume": [p["entry_id"] for p in e.runtime_data.partners]} for e in self._loaded()]

    def weather(self) -> str | None:
        """The Hestia Weather place linked to the home (its entry_id), or None. Hestia Weather shows the same link."""
        service = self.hass.data.get(DATA_CONFIG)
        return service.weather() if service else None

    async def set_weather(self, entry_id: str | None) -> str | None:
        """Links the home to this Hestia Weather place, or unlinks it with None: turned off on one side, off on both.
        Raises ValueError with a sentence to show when the place is not available."""
        await (await get_configuration(self.hass)).set_weather(entry_id)
        return self.weather()

    def twin(self, entry_id: str) -> dict[str, Any] | None:
        """The 3.x engine's learned model of a room. The 4.0 engine learns none: always « learning », None for an unknown room."""
        if not any(e.entry_id == entry_id for e in self._loaded()):
            return None
        return {"version": 1, "status": "learning", "samples": 0, "days": 0, "room": None, "precision": None, "model": None}

    def gestures(self, entry_id: str, start: datetime | str, end: datetime | str) -> list[dict[str, Any]] | None:
        """The gestures and the kWh the 3.x engine simulated. The 4.0 engine simulates none: always [], None for an unknown room."""
        return [] if any(e.entry_id == entry_id for e in self._loaded()) else None

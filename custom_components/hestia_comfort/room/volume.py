"""Rooms open onto each other: the partners and the sources they share."""
from .constants import SHARED_SOURCES


class VolumeMixin:
    """Part of ComfortCoordinator: its methods use the coordinator's own state (self)."""

    def _partners(self):
        if not self.home_configuration or not hasattr(self.home_configuration, "volume"):
            return []
        found = []
        for entry_id in self.home_configuration.volume(self.entry_id):
            entry = self.hass.config_entries.async_get_entry(entry_id)
            if entry is None:
                continue
            config = {**entry.data, **entry.options}
            found.append({"entry_id": entry_id, "title": config.get("name") or entry.title, "windows": list(config.get("windows", [])),
                          "sources": len(config.get("sources", {})),
                          "shared": {k: v for k, v in config.get("sources", {}).items() if k in SHARED_SOURCES and v}})
        return found

    def _sources(self):
        """Its own sources, plus those of the shared air it has none of: the kitchen open onto the living room is heated
        by its thermostat and breathes the air its CO₂ sensor measures. Its temperature and humidity stay its own."""
        own = dict(self.config.get("sources", {}))
        for partner in self.partners:
            for key, entity_id in partner.get("shared", {}).items():
                if key in ("heating", "heating_indicator") and self.config.get("heated") is False:
                    continue
                # The indicator goes with its thermostat: never laid over the room's own.
                if key == "heating_indicator" and own.get("heating") and "heating" not in partner["shared"]:
                    continue
                own.setdefault(key, entity_id)
        return own

    def inherited(self):
        """The sources this room reads from its shared air, by key: {"heating": "Salon"}."""
        own = self.config.get("sources", {})
        return {key: p["title"] for p in reversed(self.partners) for key in p.get("shared", {}) if key not in own and key in self.sources}

    @property
    def volume_name(self):
        """« Salon · Cuisine »: the rooms sharing one air, the best equipped first; None for a room on its own."""
        if not self.partners:
            return None
        rooms = [(len(self.config.get("sources", {})), self.config.get("name") or self.config_entry.title),
                 *((p["sources"], p["title"]) for p in self.partners)]
        return " · ".join(title for _, title in sorted(rooms, key=lambda r: (-r[0], r[1].casefold())))

"""Who is at home: the alarm, the phones, presence sensors, and the extensions turned off."""
from datetime import timedelta
import time

from homeassistant.helpers import entity_registry as er

from ..engine import people
from ..names import shown_name


# Alarmo's panel, found in the entity registry once every ten minutes (PLAN-OPTIMISATION.md, point 9): each room's
# calculation asked for it twice, through every entity of the home. A panel added or turned off is seen within ten minutes.
ALARMO, ALARMO_KEPT = "hestia_comfort_alarmo", 600
# A motion sensor no longer sees someone who reads: the room is empty once its sensors saw nobody for this long.
VACANT_AFTER = timedelta(minutes=30)


def alarmo(hass):
    """Alarmo's alarm panel, or None."""
    kept = hass.data.get(ALARMO)
    now = time.monotonic()
    if kept is None or now >= kept[0]:
        entities = getattr(er.async_get(hass), "entities", None) or {}
        kept = hass.data[ALARMO] = (now + ALARMO_KEPT, next((e.entity_id for e in entities.values() if e.domain == "alarm_control_panel"
                                                             and e.platform == people.PLATFORM and not e.disabled_by), None))
    return kept[1]


class PresenceMixin:
    """Part of ComfortCoordinator: its methods use the coordinator's own state (self)."""

    def _uses(self, key):
        """False when the person turned this integration off in the general settings."""
        home = self.home_configuration.home if self.home_configuration is not None else {}
        return key not in (home.get("disabled") or [])

    def _alarm_entity(self):
        """The home's alarm panel: the one chosen in the general settings, else Alarmo found by itself; None for none."""
        chosen = (self.home_configuration.home.get("alarm") if self.home_configuration is not None else None)
        if isinstance(chosen, str):
            return chosen or None
        return alarmo(self.hass)

    def _occupancy_entities(self):
        alarm = self._alarm_entity()
        return [*([alarm] if alarm else []), "zone.home"]

    def _alarm(self):
        entity_id = self._alarm_entity()
        state = self.hass.states.get(entity_id) if entity_id else None
        found = people.alarm(state.state if state else None)
        return {**found, "entity_id": entity_id, "name": shown_name(state, entity_id)} if found else None

    def someone_seen(self):
        """A presence sensor of the room sees someone now, whatever the phones say (a guest, a phone left off)."""
        return any((s := self.hass.states.get(e)) is not None and s.state == "on" for e in self.config.get("presence", []))

    def room_vacant(self, now):
        """Every presence sensor of the room has seen nobody for a while. False without one, or with a silent one."""
        states = [self.hass.states.get(e) for e in self.config.get("presence", [])]
        return bool(states) and all(s is not None and s.state == "off" and now - s.last_changed >= VACANT_AFTER for s in states)

    def home_empty(self):
        """Nobody at home: the alarm armed for an absence, else every person away. Unknown is not empty."""
        if self.someone_seen():
            return False
        zone = self.hass.states.get("zone.home")
        try:
            count = float(zone.state) if zone and zone.attributes.get("persons") else None
        except (TypeError, ValueError):
            count = None
        return people.occupied(self._alarm(), count) is False

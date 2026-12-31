"""Who is at home: the alarm, the phones, presence sensors, and the extensions turned off."""
from datetime import timedelta
import time

from homeassistant.helpers import entity_registry as er

from ..engine import people
from ..engine.household import empty_day
from ..foyer import household
from ..home_sheet import empty_hours
from ..names import shown_name


# The alarm panels, found in the entity registry once every ten minutes (PLAN-OPTIMISATION.md, point 9): each room's
# calculation asked for it twice, through every entity of the home. A panel added or turned off is seen within ten minutes.
PANELS, PANELS_KEPT = "hestia_comfort_alarm_panels", 600
# A motion sensor no longer sees someone who reads: the room is empty once its sensors saw nobody for this long.
VACANT_AFTER = timedelta(minutes=30)


def panels(hass):
    """The home's alarm panels: [(entity_id, platform, unique_id)]."""
    kept = hass.data.get(PANELS)
    now = time.monotonic()
    if kept is None or now >= kept[0]:
        entities = getattr(er.async_get(hass), "entities", None) or {}
        kept = hass.data[PANELS] = (now + PANELS_KEPT, sorted((e.entity_id, e.platform, str(e.unique_id)) for e in entities.values()
                                                              if e.domain == "alarm_control_panel" and not e.disabled_by))
    return kept[1]


def alarms_off(home):
    """The alarms turned off in the extensions. Alarmo's switch has always been kept as the home's alarm, "" for off."""
    return set(home.get("disabled") or []) | ({people.ALARMO} if home.get("alarm") == "" else set())


def alarm_entity(hass, home):
    """The alarm read: the one named in the settings, else the one found by itself; None without one."""
    return home.get("alarm") or people.pick(panels(hass), alarms_off(home))


def someone_home(hass):
    """What the people of Home Assistant say: True when one is at home, False when all are away, None when they say nothing.
    Not `zone.home`: its list holds only those who are in, so it is as empty with everyone away as with nobody followed."""
    states = [s.state for s in hass.states.async_all("person")]
    if "home" in states:
        return True
    return False if states and not {"unknown", "unavailable"} & set(states) else None


class PresenceMixin:
    """Part of ComfortCoordinator: its methods use the coordinator's own state (self)."""

    def _uses(self, key):
        """False when the person turned this integration off in the general settings."""
        home = self.home_configuration.home if self.home_configuration is not None else {}
        return key not in (home.get("disabled") or [])

    def _alarm_entity(self):
        """The home's alarm panel: the one of the extensions in use; None for none."""
        return alarm_entity(self.hass, self.home_configuration.home if self.home_configuration is not None else {})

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

    def home_empty(self, local):
        """Nobody at home: the alarm armed for an absence, else every person away; only when neither says anything, the
        weekday hours, when « Ma maison » says the home is empty by day. Unknown is not empty."""
        if self.someone_seen():
            return False
        said = people.occupied(self._alarm(), someone_home(self.hass))
        return empty_day(empty_hours(self.hass, household(self.home_configuration)), local) if said is None else not said

"""The home as one: the units' memories, the one advice, and the rare notifications (engine/house.py decides).

Each room's coordinator reads its sensors and asks its unit's advice here. Notifications go only to the services the
person chose (« Qui est prévenu », empty by default), and to the event `hestia_comfort_conseil` for automations.
"""
from datetime import timedelta
import logging

from homeassistant.core import callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .engine import weather, words
from .engine.house import House, Outside, Room, Unit, Window, home_advice, nothing
from .engine.household import empty_day, use_of
from .engine.i18n import N_, code
from .engine.journal import summary
from .engine.words import both
from .foyer import household

_LOGGER = logging.getLogger(__name__)
DATA = f"{DOMAIN}_home"
EVENT = f"{DOMAIN}_conseil"
# What « famille » says in the event, as in 3.x: a safety matter or an urgency.
FAMILIES = {"rain": "securite", "gust": "securite", "forgotten": "securite", "air": "urgence", "smoke": "urgence"}
SAVE_DELAY = 30
# The mobile app's button « C'est voulu », and what it sends back.
ACTION = "HESTIA_COMFORT_VOULU"


class Home:
    def __init__(self, hass):
        self.hass = hass
        self.store = Store(hass, 1, f"{DOMAIN}.house")
        self.house = House()
        # unit → its last advice, and the notifications on the phones: {(unit, subject)}.
        self.advice = {}
        self.shown = set()
        self.rained_at = None
        self._week = None
        # What the disk has or is about to have, and whether a write is on its way.
        self._kept, self._writing = None, False

    async def async_load(self):
        try:
            self.house = House.load(await self.store.async_load())
        except (KeyError, TypeError, ValueError):
            # A memory that cannot be read only starts afresh: at worst one notification said again.
            _LOGGER.warning("Hestia Confort: the home's memory could not be read", exc_info=True)
        self._kept = self.house.dump()
        self.hass.bus.async_listen("mobile_app_notification_action", self._answered)

    @property
    def language(self):
        return code(self.hass.config.language)

    def outside(self, coordinator, readings, now) -> Outside:
        """The outside and the home, as this room's calculation read them."""
        def number(key):
            value = readings[key].value if key in readings and readings[key].usable else None
            return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None
        def on(key):
            return key in readings and readings[key].value is True
        if on("rain"):
            self.rained_at = now
        raining = self.rained_at is not None and now - self.rained_at <= timedelta(minutes=weather.RAIN_KEPT)
        local = dt_util.as_local(now)
        return Outside(now=now, local=local, temperature=number("outdoor_temperature"), raining=raining, rained_at=self.rained_at if not on("rain") else None,
                       gust=number("wind_gust"), wind_from=number("wind_bearing"), polluted=on("pollution"),
                       empty=coordinator.home_empty() or (empty_day(household(coordinator.home_configuration), local) and not coordinator.someone_seen()))

    @callback
    def step(self, coordinator, outside: Outside) -> dict:
        """This room's unit decided again, its notifications sent; the other rooms of the unit show it at once."""
        rooms = [coordinator, *coordinator.partner_coordinators()]
        unit = Unit(coordinator.unit_id, coordinator.volume_name or coordinator.title, [c.facts for c in rooms if c.facts is not None])
        found, notices = self.house.step(unit, outside)
        for notice in notices:
            self._send(notice, coordinator)
        self._clear(unit.id, found)
        before, self.advice[unit.id] = self.advice.get(unit.id), found
        if before is not None and (before["subject"], before["title"]) != (found["subject"], found["title"]):
            for other in rooms[1:]:
                self.hass.async_create_task(other.async_request_refresh())
        self._save()
        if found["subject"] == "nothing" and len(unit.rooms) > 1 and coordinator.facts is not None and coordinator.facts.level["level"] is not None:
            # Nothing to do: each room says its own measure, never its neighbour's (« Confortable », then the kitchen's 19 °C).
            return nothing(Unit(unit.id, unit.name, [coordinator.facts]), outside, self.house.memories[unit.id])
        return found

    @callback
    def _save(self):
        """Written SAVE_DELAY after the first change. Asked again before that, the store starts its wait over: the rooms
        calculate more often than that, and the memory was never written before a clean stop."""
        kept = self.house.dump()
        if kept != self._kept:
            self._kept = kept
            if not self._writing:
                self._writing = True
                self.store.async_delay_save(self._written, SAVE_DELAY)

    @callback
    def _written(self):
        self._writing = False
        return self.house.dump()

    async def respond(self, coordinator, subject: str):
        """« C'est voulu », from the card or the phone: silent about it for the rest of the day."""
        now = dt_util.utcnow()
        until = self.house.want(coordinator.unit_id, subject, Outside(now=now, local=dt_util.as_local(now)))
        await coordinator.async_request_refresh()
        return until

    def synthesis(self, coordinators) -> dict:
        """The home card: the one advice of the home, and its week."""
        units = {c.unit_id: (c.volume_name or c.title, self.advice.get(c.unit_id) or c.data["advice"]) for c in coordinators}
        return {"advice": home_advice(list(units.values()), [(c.title, c.data["level"], c.data["advice"]) for c in coordinators]), "week": self._home_week(coordinators)}

    def _home_week(self, coordinators):
        """The home's last seven days, summed again only when a room completed ten minutes."""
        today = dt_util.now().date()
        key = (today, tuple((c.entry_id, c.journal.until) for c in coordinators))
        if self._week is None or self._week[0] != key:
            week = summary([(c.title, c.journal.lines(today)) for c in coordinators])
            self._week = (key, {**week, "words": words.week(week)} if week else None)
        return self._week[1]

    # ---- Notifications ----

    def _targets(self):
        service = self.hass.data.get(f"{DOMAIN}_configuration")
        return (service.home.get("notify") if service else None) or []

    @callback
    def _send(self, notice, coordinator):
        lang = self.language
        title, message, tag = notice.title[lang], notice.message[lang], f"{DOMAIN}_{notice.subject}_{notice.unit}"
        self.hass.bus.async_fire(EVENT, {"entry_id": notice.room, "piece": coordinator.volume_name or coordinator.title, "famille": FAMILIES[notice.subject],
                                         "sujet": notice.subject, "niveau": FAMILIES[notice.subject], "titre": title, "phrase": message,
                                         "nuit": bool(coordinator.facts and coordinator.facts.asleep)})
        for target in self._targets():
            data = {"title": title, "message": message}
            if target.startswith("notify.mobile_app_"):
                data["data"] = {"tag": tag, "actions": [{"action": f"{ACTION}|{notice.room}|{notice.subject}", "title": both(N_("C’est voulu"))[lang]}]}
            self._call(target, data)
        if self._targets():
            self.shown.add((notice.unit, notice.subject, tag))

    @callback
    def _clear(self, unit_id, found):
        """A notification whose reason is over leaves the phones by itself."""
        for item in [s for s in self.shown if s[0] == unit_id and s[1] != found["subject"]]:
            self.shown.discard(item)
            for target in self._targets():
                if target.startswith("notify.mobile_app_"):
                    self._call(target, {"message": "clear_notification", "data": {"tag": item[2]}})

    def _call(self, target, data):
        domain, name = target.split(".", 1)
        if not self.hass.services.has_service(domain, name):
            # A notify entity (2024.4 and later): its own service takes the title and the message only.
            if self.hass.states.get(target) is None:
                _LOGGER.warning("Hestia Confort: « %s » no longer exists, notification not sent", target)
                return
            if data["message"] == "clear_notification":
                return
            name, data = "send_message", {"entity_id": target, "title": data["title"], "message": data["message"]}
        self.hass.async_create_task(self._sent(domain, name, data))

    async def _sent(self, domain, name, data):
        try:
            await self.hass.services.async_call(domain, name, data, blocking=True)
        except Exception:  # noqa: BLE001 - a phone that cannot be reached never stops a room
            _LOGGER.warning("Hestia Confort: notification not sent by %s.%s", domain, name, exc_info=True)

    @callback
    def _answered(self, event):
        parts = str(event.data.get("action") or "").split("|")
        if len(parts) != 3 or parts[0] != ACTION:
            return
        entry = self.hass.config_entries.async_get_entry(parts[1])
        if (coordinator := getattr(entry, "runtime_data", None)) is not None:
            self.hass.async_create_task(self.respond(coordinator, parts[2]))


def room_facts(coordinator, readings, level, asleep) -> Room:
    """What the unit's advice reads of one room."""
    def value(key):
        reading = readings.get(key)
        return reading.value if reading is not None and reading.usable else None
    use = use_of(coordinator.config)
    heating = value("heating")
    purifier = value("purifier")
    return Room(id=coordinator.entry_id, name=coordinator.title, level=level, temperature=value("indoor_temperature"),
                # A measure read from the shared air counts once, in the room that has the sensor.
                co2=value("co2") if coordinator.owns("co2") else None, pm25=value("pm25") if coordinator.owns("pm25") else None,
                smoky=coordinator.level_memory.heavy.since,
                heated=coordinator.heated, heating=None if heating is None else heating == "heating", bedroom=use == "bedroom",
                kitchen=use == "kitchen" or bool({"hob", "oven", "hood"} & set(coordinator.config.get("equipment") or ())),
                asleep=asleep, purifier=purifier if isinstance(purifier, bool) else None,
                windows=[Window(e, coordinator.window_name(e), coordinator.is_open(e, readings), o.facing, o.sheltered)
                         for e, o in coordinator.openings.items()])


async def async_home(hass) -> Home:
    if DATA not in hass.data:
        hass.data[DATA] = home = Home(hass)
        hass.data[DATA + "_load"] = hass.async_create_task(home.async_load())
    if task := hass.data.get(DATA + "_load"):
        await task
    return hass.data[DATA]

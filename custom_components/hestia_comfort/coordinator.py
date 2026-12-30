"""One room: its sensors read, its level, its unit's advice, and what it lived through (engine/)."""
from dataclasses import asdict, replace
from datetime import timedelta
from functools import partial
import logging

from homeassistant.core import callback
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.helpers.storage import Store
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util

from . import cover_link, weather_link
from .configuration import DATA_CONFIG
from .const import DOMAIN, OPEN_DEBOUNCE_SECONDS, SOURCES, STARTUP_GRACE_SECONDS, VIEW_VERSION
from .engine import level as levels, shower, ventilation, words
from .engine.household import Sleep, use_of
from .engine.journal import MEASURES as JOURNAL, SLOT, Journal, RoomNights, from_history, summary
from .engine.settings import Opening, Settings, absolute_humidity, humidity_label
from .engine.verdict import verdict
from .exterior import exterior_reading
from .foyer import household
from .home import async_home, room_facts
from .names import shown_name
from .room.constants import MEASURE_COOLDOWN, MEASURES, READ
from .room.presence import PresenceMixin
from .room.readings import ReadingsMixin
from .room.volume import VolumeMixin

_LOGGER = logging.getLogger(__name__)
# What the history gives to a room that starts: the recorder keeps ten days by default.
BACKFILL = timedelta(days=10)
# The journal's measures and the room's sources behind them.
JOURNAL_SOURCES = dict(zip(JOURNAL, ("indoor_temperature", "co2", "pm25", "voc", "indoor_humidity")))
# A source that goes silent keeps its last value this long: a restart of a bridge or of another Home Assistant takes a
# minute or two, and neither the level nor an advice should come and go with it.
SILENT_KEPT = timedelta(minutes=5)
# The humidity of the last hour and a half, for a shower going on (engine/shower.py).
SHOWER_KEPT = timedelta(minutes=90)


class ComfortCoordinator(VolumeMixin, PresenceMixin, ReadingsMixin, DataUpdateCoordinator):
    def __init__(self, hass, entry):
        # A contact or a sensor that changes is shown within a second, not after the default 10 s grouping: the minute
        # tick only ages the readings and moves the clock (night, countdowns), all in memory.
        super().__init__(hass, _LOGGER, name=DOMAIN, config_entry=entry, update_interval=timedelta(seconds=60),
                         request_refresh_debouncer=Debouncer(hass, _LOGGER, cooldown=1.0, immediate=True))
        self._measure_refresh = Debouncer(hass, _LOGGER, cooldown=MEASURE_COOLDOWN, immediate=False, function=self.async_refresh)
        self._measure_ids = set()
        self.config = {**entry.data, **entry.options}
        self.settings = Settings(**self.config.get("settings", {}))
        self.home_configuration = hass.data.get(DATA_CONFIG)
        self.entry_id = entry.entry_id
        self.stop_listeners = set()
        self.started = dt_util.utcnow()
        self.opened_since = {}
        self._heard_last = {}       # source key → (its last value, when it was read)
        # window → (its state, since when) as the recorder knows it: a restart gives every state its own hour.
        self.window_since = None
        # What this room last read of Hestia Weather (weather_link.fingerprint).
        self._weather_seen = None
        # What the VMC remembers between two readings (engine/ventilation.py): its run, its rest, its turbo.
        self.vmc_memory = ventilation.Memory()
        self.level_memory = levels.Memory()
        self.humidity_points = []
        # Rooms open onto this one (no wall between them) share its air: one advice, each its own level.
        self.partners = self._partners()
        self.windows = list(self.config.get("windows", []))
        self.sources = self._sources()
        sheltered = self.config.get("rain_exposed") is False   # older rooms declared it for the whole room
        self.openings = {e: Opening.of(self.config.get("openings", {}).get(e, {}), sheltered=sheltered) for e in self.windows}
        self.drivers = {}
        self.home = None
        # What the unit's advice reads of this room (home.room_facts), for the rooms sharing its air too.
        self.facts = None
        # What the VMC's advice last read of the room's air.
        self.air = None
        self.journal = Journal()
        self._journal_store = Store(hass, 1, f"{DOMAIN}.journal.{entry.entry_id}")
        self._shown = None

    @property
    def title(self):
        return self.config.get("name") or self.config_entry.title

    @property
    def heated(self):
        return self.config.get("heated", True) is not False

    @property
    def unit_id(self):
        return "_".join(sorted([self.entry_id, *(p["entry_id"] for p in self.partners)]))

    def owns(self, key):
        return bool(self.config.get("sources", {}).get(key))

    def window_name(self, entity_id):
        return shown_name(self.hass.states.get(entity_id), entity_id)

    def is_open(self, entity_id, readings):
        """Open for the advice: a contact that bounced a few seconds is not an airing."""
        reading = readings.get(f"window:{entity_id}")
        return reading is not None and reading.value is True and reading.detail != "debounce"

    def partner_coordinators(self):
        found = []
        for partner in self.partners:
            entry = self.hass.config_entries.async_get_entry(partner["entry_id"])
            if isinstance(other := getattr(entry, "runtime_data", None), ComfortCoordinator):
                found.append(other)
        return found

    async def async_start(self):
        self.config_entry.async_on_unload(self.async_stopped)
        shared = self.home_configuration.effective_sources(self.config) if self.home_configuration else {}
        read = {k: v for k, v in self.sources.items() if k in READ or k == "heating_indicator"}
        read.update({k: s["entity_id"] for k, s in shared.items() if k in READ})
        ids = {*read.values(), *self.windows, *self.config.get("presence", []), *self._occupancy_entities()} - {""}
        self._measure_ids = {v for k, v in read.items() if k in MEASURES} - set(self.windows)
        self.drivers = self._drivers()
        self.config_entry.async_on_unload(self._measure_refresh.async_shutdown)
        if ids:
            self.config_entry.async_on_unload(async_track_state_change_event(self.hass, sorted(ids), self._changed))
        # Linked to Hestia Weather: recompute when what this room reads there changed.
        if weather_link.api(self.hass) and (place := self._weather_place()):
            self._weather_seen = weather_link.fingerprint(self.hass, place)
            self.config_entry.async_on_unload(weather_link.listen(self.hass, place, partial(self._weather_updated, place)))
        try:
            saved = await self._journal_store.async_load()
            self.journal = Journal(saved)
            self.level_memory.load((saved or {}).get("levels"))
        except (AttributeError, TypeError, ValueError):
            _LOGGER.warning("Hestia Confort: the journal of %s could not be read", self.title, exc_info=True)
        await self.async_config_entry_first_refresh()
        # What the room lived through before this start, read in Home Assistant's history without holding the start back.
        self.config_entry.async_create_background_task(self.hass, self._backfill(), f"{DOMAIN} history {self.entry_id}")

    def _drivers(self):
        """The covers of this room driven with the sun by another integration, for the « Extensions » page."""
        used = {key for key in cover_link.ADAPTERS if self._uses(key)}
        try:
            driven = cover_link.find_all(self.hass, used) if used else {}
        except Exception:  # noqa: BLE001 - a changed driver must never stop the room
            _LOGGER.warning("The covers' drivers could not be read", exc_info=True)
            return {}
        return {e: driven[m["cover_entity"]] for e, m in self.config.get("openings", {}).items()
                if m.get("shutter") == "connected" and m.get("cover_entity") in driven}

    # ---- When to compute ----

    @callback
    def _weather_updated(self, place):
        """Hestia Weather recomputed its place (every minute): this room recomputes only when what it reads there changed,
        grouped with its measures, and never inside Hestia Weather's own update."""
        seen = weather_link.fingerprint(self.hass, place)
        if seen != self._weather_seen:
            self._weather_seen = seen
            self.hass.async_create_task(self._measure_refresh.async_call())

    @callback
    def async_stopped(self):
        for listener in tuple(self.stop_listeners):
            listener()
        self.stop_listeners.clear()

    async def _changed(self, event):
        entity_id = event.data.get("entity_id")
        old, new = event.data.get("old_state"), event.data.get("new_state")
        before, after = old.state if old else None, new.state if new else None
        if entity_id in self.windows:
            if self.window_since and after in ("on", "off") and self.window_since.get(entity_id, (after,))[0] != after:
                del self.window_since[entity_id]
            elif self.window_since is not None and before in ("on", "off") and after not in ("on", "off"):
                # Silent for a moment: it will come back with the hour of its return, not the one it was opened at.
                self.window_since.setdefault(entity_id, (before, old.last_changed))
            if after != "on" or before not in ("on", "off"):
                self.opened_since.pop(entity_id, None)
            elif before == "off":
                self.opened_since[entity_id] = dt_util.utcnow()
                # Recompute right when the bounce delay ends, not at the next minute.
                self.config_entry.async_on_unload(async_call_later(self.hass, OPEN_DEBOUNCE_SECONDS + 1, self._bounce_over))
        if entity_id in self._measure_ids:
            # An attribute that changed alone (a friendly name, an icon) changes nothing here.
            if before != after:
                if entity_id == self.sources.get("pm25") and (smoke := self._reading(entity_id, "pm25", now := dt_util.utcnow())).usable:
                    self.level_memory.heavy.add(smoke.value, now)
                await self._measure_refresh.async_call()
            return
        await self.async_request_refresh()

    async def _bounce_over(self, _now):
        await self.async_refresh()

    # ---- The calculation ----

    def _readings(self, now):
        readings = {key: self._reading(entity_id, SOURCES[key], now) for key in READ if (entity_id := self.sources.get(key))}
        if self.home_configuration:
            for key, spec in self.home_configuration.live_sources(self.config).items():
                if key in READ:
                    readings[key] = exterior_reading(self.hass.states.get(spec["entity_id"]), key, spec, now=now, max_age=self.settings.max_age_seconds)
        readings = {key: self._keep(key, reading, now) for key, reading in readings.items()}
        if self.home_configuration:
            self._retain(readings)
        for entity_id in self.windows:
            reading = self._keep(f"window:{entity_id}", self._reading(entity_id, "window", now), now)
            readings[f"window:{entity_id}"] = replace(reading, detail="debounce") if self._bouncing(entity_id, reading, now) else reading
        return readings

    def _keep(self, key, reading, now):
        """The reading, or the last one of the same source when it went silent a moment ago. Not the heating: it has its own
        second source (a valve, a relay), and no level depends on it."""
        if key == "heating":
            return reading
        if reading.value is not None:
            self._heard_last[key] = reading, now
        elif reading.detail == "unavailable" and key in self._heard_last:
            last, at = self._heard_last[key]
            if last.source == reading.source and now - at <= SILENT_KEPT:
                return last
        return reading

    def _retain(self, readings):
        """A station in the sun or sheltered from the wind: what Hestia Weather retains instead of its measure."""
        place = self._weather_place()
        trust = weather_link.station_trust(self.hass, place) if place else None
        for key, name in (("outdoor_temperature", "temperature"), ("wind_gust", "wind")):
            reading = readings.get(key)
            if reading is not None and (found := weather_link.retained(trust, name)) and weather_link.from_station(self.hass, place, reading.source):
                readings[key] = replace(reading, value=found[0], quality="valid", detail=found[1])

    async def _async_update_data(self):
        self.home = self.home or await async_home(self.hass)
        now = dt_util.utcnow()
        local = dt_util.as_local(now)
        readings = self._readings(now)

        def number(key):
            reading = readings.get(key)
            value = reading.value if reading and reading.usable else None
            return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None

        nights = self.nights()
        alarm = self._alarm()
        night = nights.sleep.asleep(local) or bool(alarm and alarm["night"])
        asleep = nights.bedroom and night
        level = levels.judge(self.level_memory, now, temperature=number("indoor_temperature"), co2=number("co2"), pm25=number("pm25"), voc=number("voc"),
                             voc_usual=self.journal.usual_voc(local.date().isoformat()), asleep=asleep, heated=self.heated,
                             humidity=number("indoor_humidity"), humidity_lasts=self.journal.lasting)
        self.journal.trends(local, level["parts"])
        outside = self.home.outside(self, readings, now)
        # Said beside a level that is not comfortable; the level itself never changes for it, nor for the thermostat.
        level["nobody"] = bool(level["level"]) and (outside.empty or (not asleep and self.room_vacant(now)))
        self.facts = room_facts(self, readings, level, asleep)
        advice = self.home.step(self, outside)
        self._keep_humidity(now, number("indoor_humidity"))
        measured = {key: number(source) for key, source in JOURNAL_SOURCES.items()}
        if self.journal.add(local, measured, outside.empty, nights):
            self._tidy(local.date(), nights)
        missing = [k for k, r in readings.items() if not r.usable and k != "pollution"]
        view = {"version": VIEW_VERSION, "entry_id": self.entry_id, "area_id": self.config.get("area_id"), "title": self.title,
                "computed_at": now.isoformat(), "volume": [{"entry_id": p["entry_id"], "title": p["title"]} for p in self.partners],
                "volume_name": self.volume_name, "unit": self.unit_id, "inherited": self.inherited(),
                "bedroom": nights.bedroom, "heated": self.heated, "asleep": asleep,
                "level": {**level, "state": words.state(level), "measure": words.measure(level)},
                "advice": advice, **self._lived(local, nights),
                "humidity": {"value": number("indoor_humidity"), "label": humidity_label(number("indoor_humidity"), self.settings)},
                "openings": self._opened(readings, now), "outdoor": number("outdoor_temperature"),
                "observations": {k: asdict(r) for k, r in readings.items()}, "missing": missing,
                "entities": self._own_entities(),
                "starting": (now - self.started).total_seconds() < STARTUP_GRACE_SECONDS}
        view["verdict"] = verdict(view, self.home.language)
        # What the VMC should do now (engine/ventilation.py): « VMC conseillée » and « Turbo conseillé ».
        self.air = self._air(readings, night, now)
        running = self._vmc_running()
        view["vmc"] = {**ventilation.advise(self.air, self.config, self.vmc_memory, now, running), "running": any(running)}
        return view

    def _own_entities(self):
        """Its own sensors a tap on the card opens: the level and the night's note, when they are there and enabled."""
        registry, found = er.async_get(self.hass), {}
        for key in ("level", "night"):
            entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"{self.entry_id}_{key}")
            if entity_id and (item := registry.async_get(entity_id)) and not item.disabled_by:
                found[key] = entity_id
        return found

    def _opened(self, readings, now):
        """The room's windows as they are shown: how many are open, their names, since when."""
        opened = [e for e in self.windows if readings[f"window:{e}"].value is True]
        since = [at for e in (opened or self.windows) if (at := self._since(e))]
        return {"total": len(self.windows), "open": [self.window_name(e) for e in opened],
                "list": [{"entity_id": e, "name": self.window_name(e), "open": e in opened} for e in self.windows],
                "since": (min(since) if opened else max(since)).isoformat() if since else None}

    def _air(self, readings, night, now):
        """What the VMC's advice reads of the room's air."""
        value = lambda key: readings[key].value if key in readings and readings[key].usable else None
        humidity = value("indoor_humidity")
        return {"label": humidity_label(humidity, self.settings), "measured": humidity,
                "inside": absolute_humidity(value("indoor_temperature"), humidity),
                "outside": absolute_humidity(value("outdoor_temperature"), value("outdoor_humidity")),
                "co2": value("co2"), "co2_from": levels.CO2[0], "night": night,
                "shower": shower.episode(self.humidity_points, now, "shower" in (self.config.get("equipment") or ()))}

    def _keep_humidity(self, now, value):
        if value is not None:
            self.humidity_points.append((now.isoformat(), value))
        limit = (now - SHOWER_KEPT).isoformat()
        self.humidity_points = [p for p in self.humidity_points if p[0] >= limit]

    # ---- What the room lived through ----

    def nights(self):
        """The hours of sleep are read afresh: changed in the settings, no room is reloaded."""
        return RoomNights(Sleep.of(household(self.home_configuration), self.config.get("foyer")), use_of(self.config) == "bedroom", self.heated)

    def _tidy(self, today, nights):
        self.journal.tidy(today, nights)
        self._shown = None
        self._journal_store.async_delay_save(self._kept, 60)

    def _kept(self):
        """What a restart keeps of the room: its journal, and its levels, so that none changes while its measure does not."""
        return {**self.journal.dump(), "levels": self.level_memory.dump()}

    def _lived(self, local, nights):
        """The day's strip, the last night, the week: rebuilt only when a slot of ten minutes was completed."""
        day = local.date().isoformat()
        if self._shown is None or self._shown[0] != day:
            week = summary([("", self.journal.lines(local.date()))])
            last = self.journal.nights[0] if nights.bedroom and self.journal.nights else None
            self._shown = (day, {
                "today": self.journal.today(local),
                "night": {**last, "words": words.night(last)} if last else None,
                "nights": [{k: n[k] for k in ("day", "letter", "cause", "strong", "temperature", "co2")} for n in self.journal.nights] if nights.bedroom else [],
                "week": {"days": self.journal.week(local.date()), **week, "words": words.week(week)} if week else None})
        return self._shown[1]

    async def _backfill(self):
        """The days before this start, from the recorder: what the journal does not have yet."""
        await self._read_windows()
        now, tz = dt_util.utcnow(), dt_util.get_default_time_zone()
        start, nights = now - BACKFILL, self.nights()
        # Judged with other rules, or before the room was set up as it is: all that the recorder holds is judged again.
        again = self.journal.judged != nights.rules
        if self.journal.until and not again:
            day, slot = self.journal.until.split()
            last = dt_util.parse_datetime(f"{day}T00:00:00").replace(tzinfo=tz) + timedelta(minutes=(int(slot) + 1) * SLOT)
            start = max(start, dt_util.as_utc(last))
        # The slot going on belongs to the running room.
        end = now - timedelta(minutes=now.minute % SLOT, seconds=now.second, microseconds=now.microsecond)
        wanted = {key: entity for key, source in JOURNAL_SOURCES.items() if (entity := self.sources.get(source))}
        if start >= end or not wanted:
            self._resume(now)
            return
        try:
            from homeassistant.components.recorder import get_instance
            slots = await get_instance(self.hass).async_add_executor_job(partial(history_slots, self.hass, start, end, wanted, tz))
        except Exception:  # noqa: BLE001 - no recorder, or a failed read: the journal simply starts now
            _LOGGER.debug("Recorder history unavailable for the journal", exc_info=True)
            return
        units = {k: self.hass.states.get(e).attributes.get("unit_of_measurement") if self.hass.states.get(e) else None for k, e in wanted.items()}
        for values in slots.values():
            if units.get("temperature") == "°F" and values[0] is not None:
                values[0] = round((values[0] - 32) * 5 / 9, 2)
            if units.get("pm25") == "mg/m³" and values[2] is not None:
                values[2] = round(values[2] * 1000, 2)
        self.journal.replay(slots, nights, again)
        self._tidy(dt_util.as_local(now).date(), nights)
        self._resume(now)
        await self.async_request_refresh()

    def _resume(self, now):
        local = dt_util.as_local(now)
        levels.resume(self.level_memory, self.journal, now, local, self.journal.usual_voc(local.date().isoformat()))

    async def _read_windows(self):
        """Since when each window is as it is: Home Assistant's own hour is the restart's."""
        found = {}
        if self.windows:
            try:
                from homeassistant.components.recorder import get_instance
                found = await get_instance(self.hass).async_add_executor_job(partial(history_windows, self.hass, dt_util.utcnow(), list(self.windows)))
            except Exception:  # noqa: BLE001 - no recorder, or a failed read: the states' own hour is all there is
                _LOGGER.debug("Recorder history unavailable for the windows", exc_info=True)
        self.window_since = found

    def _since(self, entity):
        """When this window took the state it has, None while the history is not read or does not go back that far."""
        state = self.hass.states.get(entity)
        if state is None or self.window_since is None:
            return None
        kept = self.window_since.get(entity)
        return kept[1] if kept and (kept[0] == state.state or state.state not in ("on", "off")) else state.last_changed

    # ---- Small helpers ----

    def _vmc_running(self):
        """(slow speed on, fast speed on) as their entities say, None when unknown: a VMC stopped by hand is seen."""
        def on(key):
            entity = self.sources.get(key)
            state = self.hass.states.get(entity) if entity else None
            return {"on": True, "off": False}.get(state.state) if state else None
        return (on("ventilation"), on("ventilation_boost"))

    def outdoor_entity(self):
        """The outdoor temperature sensor this room reads, for the home's review (review_source.py)."""
        if self.home_configuration and (spec := self.home_configuration.effective_sources(self.config).get("outdoor_temperature")):
            return spec["entity_id"]
        return self.sources.get("outdoor_temperature")

    def _weather_place(self):
        home = self.home_configuration.home if self.home_configuration else {}
        return home.get("weather") if home.get("configured") else None


def history_slots(hass, start, end, wanted, tz):
    """The journal's slots from the recorder (blocking: runs in its executor)."""
    from . import recorder_history

    def number(state):
        try:
            return float(state)
        except (TypeError, ValueError):
            return None
    rows = recorder_history.read(hass, start, end, set(wanted.values()))
    return from_history({key: [(r.last_changed, number(r.state)) for r in rows.get(entity, [])] for key, entity in wanted.items()}, start, end, tz)


def history_windows(hass, now, entities):
    """{window: (state, since when or None)} from the recorder (blocking, like history_slots). A restart or a contact lost
    for a while (« unavailable ») does not count as a change; None: as it is since before the history."""
    from . import recorder_history

    found = {}
    for entity, rows in recorder_history.read(hass, now - BACKFILL, now, entities).items():
        rows = [r for r in rows if r.state in ("on", "off")]
        if rows:
            other = next((n for n in range(len(rows) - 1, -1, -1) if rows[n].state != rows[-1].state), None)
            found[entity] = (rows[-1].state, None if other is None else rows[other + 1].last_changed)
    return found

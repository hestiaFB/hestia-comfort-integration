"""Isolated HA 2026.10 checks; no connection to the user's running instance."""
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch
from datetime import timedelta
from homeassistant.util import dt as dt_util

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from homeassistant.config_entries import ConfigEntry, ConfigEntries, ConfigEntryState
from homeassistant.core import Event, HomeAssistant, State
from homeassistant.helpers import area_registry as ar, floor_registry as fr, device_registry as dr, entity_registry as er
from custom_components.hestia_comfort.config_flow import ComfortOptionsFlow, ComfortConfigFlow
from custom_components.hestia_comfort.coordinator import ComfortCoordinator
from custom_components.hestia_comfort.sensor import ComfortSensor
from custom_components.hestia_comfort.binary_sensor import ComfortBinary
from custom_components.hestia_comfort import async_setup


class AdapterFixture(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.hass = HomeAssistant(self.directory.name)
        self.hass.config_entries = ConfigEntries(self.hass, {})
        await self.hass.config_entries.async_initialize()
        await fr.async_load(self.hass)
        await ar.async_load(self.hass)
        dr.async_setup(self.hass)
        await dr.async_load(self.hass)
        await er.async_load(self.hass)
        ar.async_get(self.hass).async_create("Salon")
        self.entry = ConfigEntry(domain="hestia_comfort", title="Salon", unique_id="salon", version=1, minor_version=1,
            source="user", data={"name": "Salon", "area_id": "salon", "sources": {
                "indoor_temperature": "sensor.inside", "outdoor_temperature": "sensor.outside",
                "co2": "sensor.co2", "rain": "binary_sensor.rain", "pollution": "binary_sensor.pollution",
                "heating": "climate.test"}, "windows": ["binary_sensor.window"]},
            options={}, discovery_keys={}, subentries_data=[])
        for entity, value, attributes in (
            ("sensor.inside", "72", {"unit_of_measurement": "°F", "device_class": "temperature"}),
            ("sensor.outside", "10", {"unit_of_measurement": "°C", "device_class": "temperature"}),
            ("sensor.co2", "1700", {"unit_of_measurement": "ppm"}),
            ("binary_sensor.rain", "off", {}), ("binary_sensor.pollution", "off", {}),
            ("binary_sensor.window", "off", {}), ("climate.test", "heat", {"hvac_action": "idle"}),
        ):
            self.hass.states.async_set(entity, value, attributes)

    async def asyncTearDown(self):
        await self.hass.async_stop()
        self.directory.cleanup()


class AdapterTests(AdapterFixture):
    async def view(self, coordinator=None):
        return await (coordinator or ComfortCoordinator(self.hass, self.entry))._async_update_data()

    async def test_a_loaded_room_says_its_level_and_waits_ten_minutes_before_asking(self):
        coordinator = ComfortCoordinator(self.hass, self.entry)
        data = await self.view(coordinator)
        self.assertEqual((data["version"], data["area_id"]), (2, "salon"))
        self.assertEqual((data["level"]["level"], data["level"]["cause"], data["level"]["state"]["fr"]), (2, "co2", "inconfortable, air chargé"))
        # Never « rien à faire » without the measure.
        self.assertIn("1\u202f700 ppm", data["advice"]["line"]["fr"])
        later = dt_util.utcnow() + timedelta(minutes=11)
        with patch("custom_components.hestia_comfort.coordinator.dt_util.utcnow", return_value=later):
            data = await self.view(coordinator)
        self.assertEqual((data["advice"]["gesture"], data["advice"]["title"]["en"], data["verdict"]["title"]), ("open", "Air the room", "Air the room"))

    async def test_every_entity_reads_the_view(self):
        from custom_components.hestia_comfort.entities import room_keys
        coordinator = ComfortCoordinator(self.hass, self.entry)
        coordinator.data = await self.view(coordinator)
        values = {}
        for key in room_keys(coordinator)["sensor"]:
            sensor = ComfortSensor(coordinator, self.entry, key)
            values[key] = sensor.native_value
            sensor.extra_state_attributes  # noqa: B018 - read as Home Assistant reads it
            if sensor.entity_description.options:
                self.assertIn(sensor.native_value, [*sensor.entity_description.options, None])
        self.assertEqual((values["level"], values["heating_action"], values["reason"]), ("uncomfortable", "idle", "nothing"))
        self.assertNotIn("night", values)
        for key in room_keys(coordinator)["binary_sensor"]:
            self.assertIn(ComfortBinary(coordinator, self.entry, key).is_on, (True, False))

    async def test_a_bedroom_has_a_night_note(self):
        from custom_components.hestia_comfort.entities import room_keys
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        self.hass.config_entries.async_update_entry(self.entry, options={"name": "Chambre bleue"})
        coordinator = ComfortCoordinator(self.hass, self.entry)
        coordinator.data = await self.view(coordinator)
        self.assertIn("night", room_keys(coordinator)["sensor"])
        self.assertIsNone(ComfortSensor(coordinator, self.entry, "night").native_value)

    async def test_since_when_a_window_is_closed_survives_a_restart(self):
        from custom_components.hestia_comfort import coordinator as module, recorder_history
        now = dt_util.utcnow().replace(microsecond=0)
        def rows(*states):
            return [recorder_history.Row(now - timedelta(hours=h), now - timedelta(hours=h), s, {}) for h, s in states]
        with patch.object(recorder_history, "read", return_value={
                "a": rows((9, "off"), (8, "on"), (6, "off"), (1, "unavailable"), (0, "off")), "b": rows((240, "off"), (1, "unknown"), (0, "off")), "c": rows((3, "unavailable"))}):
            found = module.history_windows(self.hass, now, ["a", "b", "c"])
        self.assertEqual(found, {"a": ("off", now - timedelta(hours=6)), "b": ("off", None)})
        coordinator = ComfortCoordinator(self.hass, self.entry)
        self.assertIsNone((await self.view(coordinator))["openings"]["since"])
        coordinator.window_since = {"binary_sensor.window": found["a"]}
        self.assertEqual((await self.view(coordinator))["openings"]["since"], (now - timedelta(hours=6)).isoformat())
        # Opened then closed again: the state's own hour is the true one.
        for old, new in (("off", "on"), ("on", "off")):
            self.hass.states.async_set("binary_sensor.window", new)
            await coordinator._changed(Event("state_changed", {"entity_id": "binary_sensor.window", "old_state": State("binary_sensor.window", old), "new_state": State("binary_sensor.window", new)}))
        self.assertNotIn("binary_sensor.window", coordinator.window_since)

    async def test_the_level_survives_a_restart(self):
        first = ComfortCoordinator(self.hass, self.entry)
        await self.view(first)
        self.hass.states.async_set("sensor.co2", "1470", {"unit_of_measurement": "ppm"})
        self.assertEqual((await self.view(first))["level"]["level"], 2)
        await first._journal_store.async_save(first._kept())
        again = ComfortCoordinator(self.hass, self.entry)
        with (patch.object(again, "async_config_entry_first_refresh", AsyncMock()), patch.object(again, "_backfill", AsyncMock())):
            await again.async_start()
        self.assertEqual((await self.view(again))["level"]["level"], 2)

    async def test_the_view_says_what_a_tap_opens(self):
        coordinator = ComfortCoordinator(self.hass, self.entry)
        self.assertEqual((await self.view(coordinator))["entities"], {})
        registry = er.async_get(self.hass)
        level = registry.async_get_or_create("sensor", "hestia_comfort", f"{self.entry.entry_id}_level")
        registry.async_get_or_create("sensor", "hestia_comfort", f"{self.entry.entry_id}_night", disabled_by=er.RegistryEntryDisabler.USER)
        data = await self.view(coordinator)
        self.assertEqual(data["entities"], {"level": level.entity_id})
        self.assertEqual([(w["entity_id"], w["open"]) for w in data["openings"]["list"]], [("binary_sensor.window", False)])

    async def test_a_window_named_like_its_device_is_said_once(self):
        coordinator = ComfortCoordinator(self.hass, self.entry)
        for name, said in (("Fenêtre sud Fenêtre sud", "Fenêtre sud"), ("Fenêtre Fenêtre sud", "Fenêtre Fenêtre sud"), ("Velux", "Velux")):
            self.hass.states.async_set("binary_sensor.window", "on", {"friendly_name": name})
            self.assertEqual(coordinator.window_name("binary_sensor.window"), said)

    async def test_a_vmc_that_runs_is_said(self):
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        self.hass.config_entries.async_update_entry(self.entry, options={"sources": {**self.entry.data["sources"], "ventilation": "switch.vmc"}})
        self.assertFalse((await self.view())["vmc"]["running"])
        self.hass.states.async_set("switch.vmc", "on")
        self.assertTrue((await self.view())["vmc"]["running"])

    async def test_an_empty_room_keeps_its_level_and_says_nobody(self):
        self.hass.states.async_set("sensor.inside", "17.1", {"unit_of_measurement": "°C", "device_class": "temperature"})
        self.hass.states.async_set("sensor.co2", "600", {"unit_of_measurement": "ppm"})
        self.hass.states.async_set("climate.test", "heat", {"hvac_action": "idle", "preset_mode": "eco", "temperature": 17})
        self.hass.states.async_set("binary_sensor.seen", "off")
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        self.hass.config_entries.async_update_entry(self.entry, options={"presence": ["binary_sensor.seen"]})

        async def seen(at):
            with patch("custom_components.hestia_comfort.coordinator.dt_util.utcnow", return_value=at):
                level = (await self.view(ComfortCoordinator(self.hass, self.entry)))["level"]
            return level["level"], level["state"]["fr"]
        now = dt_util.utcnow()
        self.hass.states.get("binary_sensor.seen").last_changed = now - timedelta(minutes=29)
        self.assertEqual(await seen(now), (2, "inconfortable, froid"))
        self.assertEqual(await seen(now + timedelta(minutes=1)), (2, "inconfortable, froid (personne)"))
        self.hass.states.async_set("binary_sensor.seen", "on")
        self.assertEqual(await seen(dt_util.utcnow()), (2, "inconfortable, froid"))

    async def test_a_heating_indicator_says_when_a_silent_thermostat_runs(self):
        # Issue #12: a MOES thermostat in « heat » without hvac_action, its valve open from 03:15 to 08:46.
        self.hass.states.async_set("climate.test", "heat", {})
        self.hass.states.async_set("binary_sensor.vanne", "on")
        self.entry.data["sources"]["heating_indicator"] = "binary_sensor.vanne"
        coordinator = ComfortCoordinator(self.hass, self.entry)

        async def heating():
            coordinator.data = await self.view(coordinator)
            sensor = ComfortSensor(coordinator, self.entry, "heating_action")
            return sensor.native_value, sensor.extra_state_attributes["source"]
        self.assertEqual(await heating(), ("heating", "indicateur"))
        self.hass.states.async_set("binary_sensor.vanne", "off")
        self.assertEqual(await heating(), ("idle", "indicateur"))
        # Off is off, whatever the valve says; unavailable is unknown.
        self.hass.states.async_set("binary_sensor.vanne", "on")
        self.hass.states.async_set("climate.test", "off", {})
        self.assertEqual(await heating(), ("off", "mode"))
        self.hass.states.async_set("climate.test", "unavailable", {})
        self.assertEqual((await heating())[0], "unknown")
        # A silent indicator leaves the thermostat's own action, then nothing.
        self.hass.states.async_set("climate.test", "heat", {"hvac_action": "idle"})
        self.hass.states.async_set("binary_sensor.vanne", "unavailable")
        self.assertEqual(await heating(), ("idle", "hvac_action"))
        self.hass.states.async_set("climate.test", "heat", {})
        self.assertEqual((await heating())[0], "unknown")

    async def test_a_contact_shows_at_once_but_advice_waits_for_a_real_opening(self):
        coordinator = ComfortCoordinator(self.hass, self.entry)
        self.hass.states.async_set("binary_sensor.window", "on")
        coordinator.opened_since["binary_sensor.window"] = dt_util.utcnow()
        data = await self.view(coordinator)
        self.assertEqual(len(data["openings"]["open"]), 1)
        self.assertEqual(data["advice"]["subject"], "nothing")
        coordinator.opened_since["binary_sensor.window"] = dt_util.utcnow() - timedelta(seconds=45)
        self.assertEqual((await self.view(coordinator))["advice"]["subject"], "nothing")
        with patch("custom_components.hestia_comfort.coordinator.dt_util.utcnow", return_value=dt_util.utcnow() + timedelta(minutes=2)):
            self.assertEqual((await self.view(coordinator))["advice"]["subject"], "airing")

    async def test_rain_on_an_open_window_is_said_at_once(self):
        self.hass.states.async_set("binary_sensor.window", "on")
        self.hass.states.async_set("binary_sensor.rain", "on")
        data = await self.view()
        self.assertEqual((data["advice"]["subject"], data["advice"]["mood"], data["verdict"]["gesture"]), ("rain", "urgent", "close"))

    async def test_nothing_is_notified_unless_someone_is_chosen(self):
        sent, events = [], []
        self.hass.services.async_register("notify", "mobile_app_pixel", lambda call: sent.append(dict(call.data)))
        self.hass.bus.async_listen("hestia_comfort_conseil", lambda e: events.append(e.data))
        self.hass.states.async_set("binary_sensor.window", "on")
        self.hass.states.async_set("binary_sensor.rain", "on")
        from custom_components.hestia_comfort.configuration import get_configuration
        service = await get_configuration(self.hass)
        coordinator = ComfortCoordinator(self.hass, self.entry)
        await self.view(coordinator)
        await self.hass.async_block_till_done()
        self.assertEqual((sent, [e["sujet"] for e in events]), ([], ["rain"]))
        # Chosen in the settings: the phone is told, with « C'est voulu »; pressed, the card is quiet too.
        await service.set_notify(["notify.mobile_app_pixel"])
        coordinator.home.house.memories.clear()
        await self.view(coordinator)
        await self.hass.async_block_till_done()
        self.assertEqual(len(sent), 1)
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        self.entry.runtime_data = coordinator
        self.hass.bus.async_fire("mobile_app_notification_action", {"action": sent[0]["data"]["actions"][0]["action"]})
        await self.hass.async_block_till_done()
        self.assertNotEqual((await self.view(coordinator))["advice"]["subject"], "rain")
        await self.hass.async_block_till_done()
        self.assertEqual(sent[-1]["message"], "clear_notification")

    async def test_a_missing_measure_takes_an_advice_away_and_never_makes_one(self):
        self.hass.states.async_set("sensor.co2", "unavailable")
        data = await self.view()
        self.assertEqual((data["level"]["level"], data["level"]["unmeasured"]), (0, ["air"]))
        self.assertIn("co2", data["missing"])
        self.assertEqual(data["advice"]["line"]["fr"], "La température est bonne. L’air n’est pas mesuré.")
        self.hass.states.async_set("sensor.inside", "unavailable", {"unit_of_measurement": "°F", "device_class": "temperature"})
        data = await self.view()
        self.assertEqual((data["verdict"]["gesture"], data["verdict"]["state"]), ("check_sensors", "starting"))

    async def test_a_source_silent_for_a_moment_keeps_its_last_value(self):
        coordinator = ComfortCoordinator(self.hass, self.entry)
        self.hass.states.async_set("sensor.co2", "1700", {"unit_of_measurement": "ppm"})
        self.hass.states.async_set("binary_sensor.window", "on")
        before, start = await self.view(coordinator), dt_util.utcnow()
        for entity in ("sensor.co2", "binary_sensor.window"):
            self.hass.states.async_set(entity, "unavailable")
        for minutes, silent in ((3, False), (6, True)):
            with patch("custom_components.hestia_comfort.coordinator.dt_util.utcnow", return_value=start + timedelta(minutes=minutes)):
                data = await self.view(coordinator)
            self.assertEqual("co2" in data["missing"], silent)
            self.assertEqual(data["openings"]["list"][0]["open"], not silent)
            self.assertEqual(data["level"]["level"] == before["level"]["level"], not silent)

    async def test_heavy_smoke_is_counted_at_the_hour_of_each_measure(self):
        self.entry.data["sources"]["pm25"] = "sensor.pm25"
        coordinator, start = ComfortCoordinator(self.hass, self.entry), dt_util.utcnow()
        coordinator._measure_ids = {"sensor.pm25"}
        for seconds, value in ((0, "177"), (267, "60")):
            old = self.hass.states.get("sensor.pm25")
            self.hass.states.async_set("sensor.pm25", value, {"unit_of_measurement": "µg/m³", "device_class": "pm25"})
            with (patch("custom_components.hestia_comfort.coordinator.dt_util.utcnow", return_value=start + timedelta(seconds=seconds)),
                  patch.object(coordinator._measure_refresh, "async_call", AsyncMock())):
                await coordinator._changed(SimpleNamespace(data={"entity_id": "sensor.pm25", "old_state": old, "new_state": self.hass.states.get("sensor.pm25")}))
        self.assertEqual(coordinator.level_memory.heavy.since, start)

    async def test_a_window_back_from_a_silence_keeps_its_hour(self):
        coordinator = ComfortCoordinator(self.hass, self.entry)
        coordinator.window_since = {}
        self.hass.states.async_set("binary_sensor.window", "on")
        opened = self.hass.states.get("binary_sensor.window").last_changed
        for state in ("unavailable", "on"):
            old = self.hass.states.get("binary_sensor.window")
            self.hass.states.async_set("binary_sensor.window", state)
            with patch.object(coordinator, "async_request_refresh", AsyncMock()):
                await coordinator._changed(SimpleNamespace(data={"entity_id": "binary_sensor.window", "old_state": old,
                                                                 "new_state": self.hass.states.get("binary_sensor.window")}))
            self.assertEqual(coordinator._since("binary_sensor.window"), opened)

    async def test_clock_expires_unchanged_values(self):
        coordinator = ComfortCoordinator(self.hass, self.entry)
        await self.view(coordinator)
        # Beyond the three-hour expiry with no news from the sensor or its device, a measure is no longer current.
        with patch("custom_components.hestia_comfort.coordinator.dt_util.utcnow", return_value=dt_util.utcnow() + timedelta(hours=4)):
            expired = await self.view(coordinator)
        self.assertEqual(expired["observations"]["co2"]["quality"], "stale")
        self.assertIsNone(expired["level"]["level"])
        self.assertEqual(expired["verdict"]["state"], "neutral")
        # The window contact and the heating action are states: hours without change keep them known.
        self.assertEqual(expired["observations"]["window:binary_sensor.window"]["quality"], "valid")
        self.assertEqual(expired["observations"]["heating"]["quality"], "valid")

    async def test_state_changes_refresh_and_unload_leaves_nothing_behind(self):
        self.hass.states.async_set("binary_sensor.window", "on")
        before = dict(self.hass.bus.async_listeners())
        self.entry._async_set_state(self.hass, ConfigEntryState.SETUP_IN_PROGRESS, None)
        coordinator = ComfortCoordinator(self.hass, self.entry)
        await coordinator.async_start()
        self.hass.states.async_set("binary_sensor.rain", "on")
        await self.hass.async_block_till_done()
        self.assertEqual(coordinator.data["advice"]["subject"], "rain")
        self.hass.states.async_set("sensor.co2", "900", {"unit_of_measurement": "ppm"})
        await self.hass.async_block_till_done()
        await self.entry._async_process_on_unload(self.hass)
        await coordinator.async_shutdown()
        # The home's own listener (« C'est voulu » on a phone) lives as long as Home Assistant; stores write once more at its stop.
        kept = ("homeassistant_final_write", "mobile_app_notification_action")
        self.assertEqual({k: v for k, v in self.hass.bus.async_listeners().items() if k not in kept},
                         {k: v for k, v in before.items() if k not in kept})
        self.assertFalse(coordinator.stop_listeners)

    async def test_the_days_before_the_start_come_from_the_recorder(self):
        from custom_components.hestia_comfort.recorder_history import Row
        now = dt_util.utcnow()

        class FakeRecorder:
            async def async_add_executor_job(self, function, *args):
                return function(*args)
        rows = {"sensor.inside": [Row(now - timedelta(days=9), now - timedelta(days=9), "68", {})],
                "sensor.co2": [Row(now - timedelta(days=9), now - timedelta(days=9), "1200", {})]}
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        self.hass.config_entries.async_update_entry(self.entry, options={"name": "Chambre bleue"})
        coordinator = ComfortCoordinator(self.hass, self.entry)
        with patch("homeassistant.components.recorder.get_instance", return_value=FakeRecorder()), \
                patch("custom_components.hestia_comfort.recorder_history.read", return_value=rows), \
                patch.object(coordinator, "async_request_refresh", AsyncMock()):
            await coordinator._backfill()
        data = await self.view(coordinator)
        self.assertEqual((data["night"]["letter"], data["night"]["temperature"], data["night"]["co2"]), ("B", 20.0, 1200))
        self.assertGreaterEqual(len(data["nights"]), 7)
        self.assertEqual(data["week"]["letter"], "B")

    async def test_an_unchanged_value_is_current_when_its_device_just_spoke(self):
        from types import SimpleNamespace
        coordinator = ComfortCoordinator(self.hass, self.entry)
        five_hours = (dt_util.utcnow() - timedelta(hours=5)).timestamp()
        self.hass.states.async_set("sensor.hum", "72", {"unit_of_measurement": "%", "device_class": "humidity"}, timestamp=five_hours)
        self.hass.states.async_set("sensor.thermo", "19.9", {"unit_of_measurement": "°C", "device_class": "temperature"})
        now = dt_util.utcnow()
        registry = SimpleNamespace(async_get=lambda eid: SimpleNamespace(device_id="probe"))
        siblings = [SimpleNamespace(entity_id="sensor.hum"), SimpleNamespace(entity_id="sensor.thermo")]
        with patch("homeassistant.helpers.entity_registry.async_get", return_value=registry), \
             patch("homeassistant.helpers.entity_registry.async_entries_for_device", return_value=siblings):
            self.assertEqual(coordinator._reading("sensor.hum", "humidity", now).quality, "valid")
        lonely = SimpleNamespace(async_get=lambda eid: SimpleNamespace(device_id=None))
        with patch("homeassistant.helpers.entity_registry.async_get", return_value=lonely):
            self.assertEqual(coordinator._reading("sensor.hum", "humidity", now).quality, "stale")

    async def test_a_chatty_measure_is_grouped_and_a_window_is_shown_at_once(self):
        coordinator = ComfortCoordinator(self.hass, self.entry)
        coordinator._measure_ids = {"sensor.co2"}
        def event(entity_id, before, after):
            return SimpleNamespace(data={"entity_id": entity_id, "old_state": SimpleNamespace(state=before),
                                         "new_state": SimpleNamespace(state=after)})
        with patch.object(coordinator, "async_request_refresh", AsyncMock()) as now, \
                patch.object(coordinator._measure_refresh, "async_call", AsyncMock()) as grouped:
            await coordinator._changed(event("sensor.co2", "640", "655"))
            await coordinator._changed(event("sensor.co2", "655", "655"))  # an attribute alone
            self.assertEqual((now.await_count, grouped.await_count), (0, 1))
            await coordinator._changed(event("climate.vt", "heat", "off"))
            self.assertEqual(now.await_count, 1)

    async def test_adaptive_cover_pro_window_size_and_bearing_come_from_its_settings(self):
        from types import SimpleNamespace
        from custom_components.hestia_comfort import cover_link
        entry = SimpleNamespace(data={}, options={"set_azimuth": 273.0, "window_width": 1.4, "window_height": 0.96})
        hass = SimpleNamespace(states=SimpleNamespace(get=lambda e: None), config_entries=SimpleNamespace(async_get_entry=lambda i: entry))
        self.assertEqual(cover_link.facts(hass, {"entry": "acp"}), {"azimuth": 273.0, "reason": None, "width": 1.4, "height": 0.96})

    async def test_a_driver_turned_off_is_not_read(self):
        from custom_components.hestia_comfort import cover_link
        registry = er.async_get(self.hass)
        cover = registry.async_get_or_create("cover", "demo", "volet", suggested_object_id="volet")
        registry.async_get_or_create("switch", "cover_extender", f"cover_extender_switch_{cover.id}_lock", suggested_object_id="volet_lock")
        self.assertIn("cover.volet", cover_link.find_all(self.hass))
        self.assertNotIn("cover.volet", cover_link.find_all(self.hass, {"adaptive_cover_pro", "cover_automatic"}))

    async def test_the_old_situation_and_gesture_entities_go(self):
        from custom_components.hestia_comfort.entities import async_clean
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        registry = er.async_get(self.hass)
        coordinator = ComfortCoordinator(self.hass, self.entry)
        old = registry.async_get_or_create("sensor", "hestia_comfort", f"{self.entry.entry_id}_learning", config_entry=self.entry)
        kept = registry.async_get_or_create("sensor", "hestia_comfort", f"{self.entry.entry_id}_heating_action", config_entry=self.entry)
        async_clean(self.hass, self.entry, coordinator)
        self.assertIsNone(registry.async_get(old.entity_id))
        self.assertIsNotNone(registry.async_get(kept.entity_id))

    async def test_the_room_carrying_a_shared_air_shows_only_that_air(self):
        from types import SimpleNamespace
        from custom_components.hestia_comfort.entities import async_clean, volume_id
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        registry, devices = er.async_get(self.hass), dr.async_get(self.hass)
        salon = devices.async_get_or_create(config_entry_id=self.entry.entry_id, identifiers={("hestia_comfort", self.entry.entry_id)}, name="Salon")
        humidity = registry.async_get_or_create("sensor", "hestia_comfort", f"{self.entry.entry_id}_humidity", config_entry=self.entry,
                                                device_id=salon.id, suggested_object_id="salon_humidite")
        coordinator = SimpleNamespace(entry_id=self.entry.entry_id, partners=[{"entry_id": "cuisine"}], volume_name="Salon · Cuisine",
                                      config={"name": "Salon"}, config_entry=self.entry)
        async_clean(self.hass, self.entry, coordinator)
        shared = next(d for d in dr.async_entries_for_config_entry(devices, self.entry.entry_id)
                      if ("hestia_comfort", volume_id(coordinator)) in d.identifiers)
        self.assertEqual(shared.name, "Salon · Cuisine")
        # Same entity, same history: only its device changes, and the room's own device is gone.
        self.assertEqual(registry.async_get(humidity.entity_id).device_id, shared.id)
        self.assertIsNone(devices.async_get(salon.id))

    async def test_two_rooms_of_one_air_each_say_their_own_measure(self):
        from custom_components.hestia_comfort.engine import level as levels
        from custom_components.hestia_comfort.engine.house import House, Outside, Room
        from custom_components.hestia_comfort.home import Home
        now = dt_util.utcnow()
        level = lambda t: levels.judge(levels.Memory(), now, temperature=t, co2=600)
        rooms = [SimpleNamespace(unit_id="air", volume_name="Salon · Cuisine", title=name, facts=Room(name, name, level(t), temperature=t, co2=600))
                 for name, t in (("Salon", 21.5), ("Cuisine", 19.1))]
        for one, other in (rooms, rooms[::-1]):
            one.partner_coordinators = lambda other=other: [other]
        home = Home(self.hass)
        home.house, home._kept = House(), None
        outside = Outside(now=now, local=dt_util.as_local(now), temperature=8)
        salon, kitchen = (home.step(room, outside) for room in rooms)
        self.assertEqual(salon["line"]["fr"], "La température et l’air sont bons.")
        self.assertEqual(kitchen["line"]["fr"], "Il fait un peu frais : 19,1 °C.")

    async def test_a_room_changed_while_it_starts_is_read_again(self):
        """« Ma maison » mends a room during the start: it is loaded again, not at the next restart."""
        import custom_components.hestia_comfort as brick
        self.hass.config_entries._entries[self.entry.entry_id] = self.entry
        again = []
        async def forward(entry, platforms):
            self.hass.config_entries.async_update_entry(entry, options={**entry.options, "heated": True})
        class Store:
            def __init__(self, *_):
                pass
            async def async_remove(self):
                pass
        async def nothing(*_, **__):
            return SimpleNamespace(home={})
        coordinator = SimpleNamespace(async_start=nothing)
        with (patch.object(self.hass.config_entries, "async_forward_entry_setups", forward),
              patch.object(self.hass.config_entries, "async_schedule_reload", again.append),
              patch.object(brick, "get_configuration", nothing), patch.object(brick, "async_setup_panel", nothing),
              patch.object(brick.home_sheet, "async_follow", nothing), patch.object(brick, "ComfortCoordinator", lambda *_: coordinator),
              patch.object(brick, "async_clean", lambda *_: None), patch.object(brick, "Store", Store)):
            await brick.async_setup_entry(self.hass, self.entry)
        self.assertEqual(again, [self.entry.entry_id])

    async def test_options_constructor(self):
        self.assertIsInstance(ComfortOptionsFlow(), ComfortOptionsFlow)

    async def test_only_read_websocket_no_equipment_service(self):
        before = self.hass.services.async_services()
        await async_setup(self.hass, {})
        self.assertEqual(self.hass.services.async_services(), before)

    async def test_panel_room_creates_one_zone(self):
        er.async_get(self.hass).async_get_or_create("sensor", "fixture", "room", suggested_object_id="room")
        self.hass.states.async_set("sensor.room", "21", {"unit_of_measurement": "°C", "device_class": "temperature"})
        flow = ComfortConfigFlow()
        flow.hass = self.hass
        flow.context = {"source": "user"}
        result = await flow.async_step_user({"panel_config": {"name": "Salon", "area_id": "salon",
            "sources": {"indoor_temperature": "sensor.room"}, "windows": [], "settings": {"minimum": 20, "maximum": 24}}})
        self.assertEqual(result["data"]["area_id"], "salon")
        self.assertNotIn("co2", result["data"]["sources"])


if __name__ == "__main__":
    unittest.main()

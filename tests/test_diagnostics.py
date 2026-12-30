"""« Télécharger les diagnostics »: one file that explains a room's advice, without the home's coordinates."""
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from homeassistant.config_entries import ConfigEntries, ConfigEntry, ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er, floor_registry as fr
from custom_components.hestia_comfort.configuration import get_configuration
from custom_components.hestia_comfort.diagnostics import async_get_config_entry_diagnostics
from custom_components.hestia_comfort.engine.house import House, Memory
from custom_components.hestia_comfort.engine.journal import Journal


class Diagnostics(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.hass = HomeAssistant(self.temp.name)
        self.hass.config_entries = ConfigEntries(self.hass, {})
        await self.hass.config_entries.async_initialize()
        await fr.async_load(self.hass)
        await ar.async_load(self.hass)
        dr.async_setup(self.hass)
        await dr.async_load(self.hass)
        await er.async_load(self.hass)
        await get_configuration(self.hass)

    async def asyncTearDown(self):
        await self.hass.async_stop()
        self.temp.cleanup()

    async def test_one_file_with_the_advice_the_sensors_and_what_the_room_lived(self):
        self.hass.states.async_set("sensor.t", "18.2", {"unit_of_measurement": "°C", "device_class": "temperature", "entity_picture": "x"})
        self.hass.states.async_set("climate.vt", "off", {"hvac_mode": "off", "preset_mode": "eco", "temperature": 17,
                                                          "specific_states": {"hvac_off_reason": "hvac_off_manual"}})
        entry = ConfigEntry(domain="hestia_comfort", title="Chambre P", unique_id="p", version=1, minor_version=1, source="user",
                            data={"name": "Chambre P", "area_id": None, "sources": {"indoor_temperature": "sensor.t", "heating": "climate.vt",
                                                                                     "co2": "sensor.gone"},
                                  "windows": ["binary_sensor.w"]},
                            options={}, discovery_keys={}, subentries_data=[])
        journal = Journal()
        journal.voc["2026-10-25"] = 120
        house = House()
        house.memories["p"] = Memory(past=[("2026-10-24T20:00", 1700)])
        entry.runtime_data = SimpleNamespace(data={"advice": {"subject": "nothing"}, "missing": [], "observations": {}}, journal=journal,
                                             home=SimpleNamespace(house=house), unit_id="p", home_configuration=None)
        self.hass.config_entries._entries[entry.entry_id] = entry
        entry._async_set_state(self.hass, ConfigEntryState.LOADED, None)
        result = await async_get_config_entry_diagnostics(self.hass, entry)
        json.dumps(result)  # Home Assistant writes it as JSON.
        self.assertEqual(result["view"]["advice"]["subject"], "nothing")
        self.assertEqual(result["journal"]["voc"], {"2026-10-25": 120})
        self.assertEqual(result["memory"]["past"], [("2026-10-24T20:00", 1700)])
        self.assertEqual(result["states"]["source:indoor_temperature"]["attributes"], {"unit_of_measurement": "°C", "device_class": "temperature"})
        self.assertEqual(result["states"]["source:heating"]["attributes"]["specific_states"]["hvac_off_reason"], "hvac_off_manual")
        self.assertTrue(result["states"]["source:co2"]["missing"])
        self.assertIn("binary_sensor.w", result["states"]["window:binary_sensor.w"]["entity_id"])

    async def test_the_alarm_setting_is_kept_apart(self):
        config = await get_configuration(self.hass)
        before = config.revision()
        snapshot = await config.set_alarm("alarm_control_panel.maison")
        self.assertEqual(snapshot["home"]["alarm"], "alarm_control_panel.maison")
        # Choosing the alarm never blocks a room being edited at the same time.
        self.assertEqual(config.revision(), before)
        self.assertEqual((await config.set_alarm(""))["home"]["alarm"], "")
        with self.assertRaises(ValueError):
            await config.set_alarm("light.salon")

    async def test_an_extension_is_turned_off_for_every_room(self):
        """Alarmo off is no alarm, on is Alarmo found by itself; Versatile Thermostat and Adaptive Cover Pro are listed when off."""
        config = await get_configuration(self.hass)
        self.assertEqual((await config.set_extension("alarmo", False))["home"]["alarm"], "")
        self.assertIsNone((await config.set_extension("alarmo", True))["home"]["alarm"])
        self.assertEqual((await config.set_extension("versatile_thermostat", False))["home"]["disabled"], ["versatile_thermostat"])
        self.assertEqual((await config.set_extension("adaptive_cover_pro", False))["home"]["disabled"], ["versatile_thermostat", "adaptive_cover_pro"])
        self.assertEqual((await config.set_extension("versatile_thermostat", True))["home"]["disabled"], ["adaptive_cover_pro"])
        with self.assertRaises(ValueError):
            await config.set_extension("scheduler", False)
        # Turned off, the room reads neither the thermostat's setpoints nor the covers' driver.
        from custom_components.hestia_comfort.coordinator import ComfortCoordinator
        room = SimpleNamespace(home_configuration=config, hass=self.hass, sources={"heating": "climate.vt"}, config={"openings": {}}, logger=None)
        room._uses = lambda key: ComfortCoordinator._uses(room, key)
        self.assertFalse(room._uses("adaptive_cover_pro"))
        self.assertTrue(room._uses("versatile_thermostat"))
        self.assertEqual(ComfortCoordinator._drivers(room), {})

    async def test_coordinates_are_removed(self):
        from custom_components.hestia_comfort.diagnostics import TO_REDACT
        from homeassistant.components.diagnostics import async_redact_data
        self.assertEqual(async_redact_data({"latitude": 43.5, "x": {"longitude": 5.4}}, TO_REDACT),
                         {"latitude": "**REDACTED**", "x": {"longitude": "**REDACTED**"}})

    async def test_people_are_counted_not_named_nor_placed(self):
        """A person's zone may be a town or an address (issue #41): only « at home » or « away » is kept."""
        from custom_components.hestia_comfort.diagnostics import TO_REDACT, _state, _without_names
        from homeassistant.components.diagnostics import async_redact_data
        self.hass.states.async_set("person.frank", "Bureau Marseille")
        self.hass.states.async_set("person.lea", "home")
        self.assertEqual(_state(self.hass, "person.frank")["state"], "not_home")
        self.assertEqual(_state(self.hass, "person.lea")["state"], "home")
        view = {"advice": {"extended": {"people": {"home": ["Léa"], "away": ["Frank"]}}}, "context": [{"people": {"home": []}}]}
        self.assertEqual(_without_names(view), {"advice": {"extended": {"people": {"home": 1, "away": 1}}},
                                                "context": [{"people": {"home": 0}}]})
        self.assertEqual(async_redact_data({"config": {"persons": ["person.frank"]}}, TO_REDACT), {"config": {"persons": "**REDACTED**"}})


if __name__ == "__main__":
    unittest.main()

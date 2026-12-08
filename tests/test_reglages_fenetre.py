"""Issue 105: every setting the panel saves on a window reaches the room without breaking its update."""
import unittest

from homeassistant.config_entries import ConfigEntry

from tests.test_ha_adapter import AdapterFixture
from custom_components.hestia_comfort.coordinator import ComfortCoordinator


class WindowSettingsTests(AdapterFixture):
    async def update(self, meta):
        entry = ConfigEntry(domain="hestia_comfort", title="Salon", unique_id="salon-fenetre", version=1, minor_version=1,
                            source="user", data=self.entry.data, options={"openings": {"binary_sensor.window": meta}},
                            discovery_keys={}, subentries_data=[])
        return await ComfortCoordinator(self.hass, entry)._async_update_data()

    async def test_a_window_with_its_own_glazing_still_updates(self):
        data = await self.update({"exposure": "S", "kind": "window", "sheltered": False, "glazing": "triple"})
        self.assertEqual(data["assessment"]["openings"][0]["exposure"], "S")

    async def test_a_manual_shutter_habit_still_updates(self):
        data = await self.update({"exposure": "O", "kind": "window", "sheltered": False, "shutter": "manual",
                                  "shutter_habit": "closed"})
        self.assertEqual(data["assessment"]["openings"][0]["exposure"], "O")

    async def test_an_obstacle_in_front_still_updates(self):
        data = await self.update({"exposure": "E", "kind": "window", "sheltered": False, "obstacle": "high"})
        self.assertEqual(data["assessment"]["openings"][0]["exposure"], "E")

    async def test_every_window_setting_the_panel_saves_at_once(self):
        # What configuration.py keeps for a window, all together (Pour aller plus loin included).
        data = await self.update({"exposure": "SO", "kind": "french", "sheltered": True, "azimuth": 220, "shutter": "manual",
                                  "shutter_habit": "varies", "glazing": "simple", "obstacle": "low", "width": 1.2,
                                  "height": 2.1, "overhang_depth": 0.5, "overhang_gap": 0.2})
        self.assertEqual(data["assessment"]["openings"][0]["exposure"], "SO")


if __name__ == "__main__":
    unittest.main()

"""A room whose sensor went silent never holds the light, and the light's memory survives a restart."""
import asyncio
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from custom_components.hestia_comfort import light_driver
from custom_components.hestia_comfort.engine import light_plan as lp

CALM = {"gesture": "none", "level": "calm", "mood": "calm"}
WAITING = {"gesture": "none", "level": "neutral", "mood": "neutral"}
GESTURE = {"gesture": "open", "level": "action", "mood": "action"}


class SilentRoomLightTest(unittest.TestCase):
    def test_a_waiting_room_does_not_outrank_the_calm_ones(self):
        # 27 November: the bathroom « Conseil en attente » held the LED orange on its last gesture, the house calm.
        self.assertEqual(lp.state_key(lp.for_light([CALM, WAITING, CALM])), "calm")

    def test_a_gesture_still_wins(self):
        self.assertEqual(lp.state_key(lp.for_light([WAITING, GESTURE, CALM])), "action")

    def test_only_rooms_without_a_look_leave_the_light_as_it_is(self):
        self.assertIsNone(lp.for_light([WAITING]))
        self.assertIsNone(lp.for_light([]))


class FakeStore:
    saved = {}

    def __init__(self, *_):
        pass

    async def async_load(self):
        return FakeStore.saved.get("data")

    def async_delay_save(self, data, _delay):
        FakeStore.saved["data"] = data()


class LightMemoryTest(unittest.TestCase):
    def setUp(self):
        FakeStore.saved = {}

    def driver(self):
        with patch.object(light_driver, "Store", FakeStore):
            return light_driver.LightDriver(SimpleNamespace(), SimpleNamespace(home={}))

    def test_how_the_light_was_survives_a_restart(self):
        before = self.driver()
        before.kept = {"light.led": {"on": True, "rgb_color": [170, 214, 229], "brightness": 102}}
        before.speeds = {"light.led": ("number.led_speed", "128")}
        before.mains = {"light.strip": {"kept": {"on": False}, "users": {"light.led"}}}
        before._save()
        after = self.driver()
        asyncio.run(after.async_load())
        self.assertEqual(after.kept, before.kept)
        self.assertEqual(after.speeds, before.speeds)
        self.assertEqual(after.mains, before.mains)

    def test_nothing_is_written_while_nothing_changes(self):
        driver = self.driver()
        asyncio.run(driver.async_load())
        driver._save()
        self.assertNotIn("data", FakeStore.saved)
        driver.kept["light.led"] = {"on": False}
        driver._save()
        self.assertIn("data", FakeStore.saved)


if __name__ == "__main__":
    unittest.main()

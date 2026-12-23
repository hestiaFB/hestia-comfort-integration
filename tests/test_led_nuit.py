"""The LED blinking orange all night (23 December): a light woken for a gesture still read off for a moment, was taken
for a hand switch-off, and the gesture's colour was then remembered as how the light was before Hestia-FB."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from custom_components.hestia_comfort import light_driver
from custom_components.hestia_comfort.engine import light_plan as lp

LED = "light.led"
RULE = {"entity_id": LED, "follow": "home", "night": True, "presence": False, "wake": True,
        "states": {"calm": {"colour": "#3dcfff", "effect": "solid", "brightness": 50},
                   "action": {"colour": "#e78c36", "effect": "blink", "brightness": 70}}}
ORANGE, BLUE = [231, 140, 54], [61, 207, 255]


class FakeStore:
    def __init__(self, *_a):
        pass

    async def async_load(self):
        return None

    def async_delay_save(self, *_a):
        pass


class Light:
    """A light that answers a call only when told to, like a real one a moment later."""
    def __init__(self, on=False, rgb=None, at=None):
        self.set(on, rgb, at or datetime(2026, 12, 16, 7, tzinfo=timezone.utc))

    def set(self, on, rgb, at):
        self.state = "on" if on else "off"
        self.attributes = {"rgb_color": rgb, "brightness": 178, "supported_features": 0, "effect_list": ["Blink", "Solid"]} if on else {}
        self.last_changed = at


class LedTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 16, 7, 50, tzinfo=timezone.utc)
        self.led, self.calls, self.mood = Light(), [], "action"
        hass = SimpleNamespace(states=SimpleNamespace(get=lambda e: self.led if e == LED else None))
        with patch.object(light_driver, "Store", FakeStore):
            self.driver = light_driver.LightDriver(hass, SimpleNamespace(home={}))
        self.driver.rules = lambda: [RULE]
        self.driver.verdict = lambda _f: {"mood": self.mood}
        self.driver._call = lambda service, entity_id, data: (self.calls.append((service, data)),
                                                              self.driver.sent.__setitem__(entity_id, self.now))
        self.driver._wake_main = self.driver._set_speed = lambda *_a: None
        self.driver._save = lambda: None

    def refresh(self, hour):
        with patch.object(light_driver.dt_util, "now", lambda: self.now.replace(hour=hour)), \
             patch.object(light_driver, "light_plan", lp):
            self.driver.refresh()

    def test_a_light_not_answered_yet_is_not_switched_off_by_hand(self):
        self.refresh(8)                      # the gesture wakes the LED
        self.assertEqual(self.driver.kept[LED], {"on": False})
        self.refresh(8)                      # read again before the LED answers: still off
        self.assertEqual(self.driver.kept[LED], {"on": False})
        self.led.set(True, ORANGE, self.now + timedelta(seconds=1))
        self.mood = "calm"
        self.refresh(11)                     # calm: blue, and « before » is still off
        self.assertEqual(self.driver.kept[LED], {"on": False})
        self.led.set(True, BLUE, self.now + timedelta(seconds=2))
        self.refresh(22)                     # night: put back as it was, off — never orange
        self.assertEqual(self.calls[-1], ("turn_off", {}))

    def test_a_real_switch_off_by_hand_still_counts(self):
        self.refresh(8)
        self.led.set(True, ORANGE, self.now + timedelta(seconds=1))
        self.refresh(8)
        self.led.set(False, None, self.now + timedelta(minutes=5))
        self.refresh(8)
        self.assertNotIn(LED, self.driver.kept)

    def test_an_advice_colour_is_never_remembered_as_before(self):
        self.mood = "calm"
        self.led.set(True, ORANGE, self.now)
        self.refresh(11)
        self.assertEqual(self.driver.kept[LED], {"on": False})

    def test_an_orange_already_remembered_is_forgotten(self):
        self.driver.kept[LED] = {"on": True, "rgb_color": ORANGE, "brightness": 178, "effect": "Blink"}
        self.mood = "calm"
        self.led.set(True, BLUE, self.now)
        self.refresh(22)
        self.assertEqual(self.calls[-1], ("turn_off", {}))

    def test_the_persons_own_colour_is_kept(self):
        self.mood = "action"
        self.led.set(True, [255, 0, 255], self.now)
        self.refresh(11)
        self.assertEqual(self.driver.kept[LED]["rgb_color"], [255, 0, 255])
        self.assertTrue(lp.wears_advice(RULE, {"on": True, "rgb_color": [255, 155, 60]}))  # orange scaled to 255


if __name__ == "__main__":
    unittest.main()

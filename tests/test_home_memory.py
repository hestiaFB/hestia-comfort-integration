"""The home's memory (« C'est voulu », notifications said, airings) reaches the disk while the rooms go on calculating."""
from datetime import timedelta
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from custom_components.hestia_comfort.engine.house import Memory
from custom_components.hestia_comfort.home import Home
from homeassistant.util import dt as dt_util


class Store:
    """Home Assistant's own rule: a save asked again before the first is written starts the wait over."""

    def __init__(self):
        self.asked, self.func = 0, None

    def async_delay_save(self, func, delay):
        self.asked, self.func = self.asked + 1, func


class HomeMemory(unittest.TestCase):
    def test_a_change_is_written_once_and_the_next_one_too(self):
        home = Home.__new__(Home)
        home.store = store = Store()
        from custom_components.hestia_comfort.engine.house import House
        home.house, home._writing = House(), False
        home._kept = home.house.dump()
        home._save()
        self.assertEqual(store.asked, 0)
        until = dt_util.utcnow() + timedelta(hours=6)
        home.house.memories["salon"] = Memory(wanted={"air": until})
        for _ in range(10):
            home._save()
        self.assertEqual(store.asked, 1)
        self.assertEqual(store.func()["units"]["salon"]["wanted"], {"air": until.isoformat()})
        home.house.memories["salon"].told["rain"] = 1
        home._save()
        home.house.memories["salon"].told["rain"] = 2
        home._save()
        self.assertEqual(store.asked, 2)


if __name__ == "__main__":
    unittest.main()

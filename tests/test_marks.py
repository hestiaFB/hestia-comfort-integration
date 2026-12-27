"""The marks beside the level (engine/marks.py): they explain it and never change it."""
from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "hestia_comfort"))
from engine import words  # noqa: E402
from engine.house import home_advice  # noqa: E402
from engine.level import Memory, judge  # noqa: E402
from engine.marks import heating, marks  # noqa: E402

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)


def level(low=None, nobody=False, **measures):
    found = judge(Memory(), NOW, **measures)
    found["marks"] = marks(found, low, nobody)
    return found


class Marks(unittest.TestCase):
    def test_what_the_thermostat_says(self):
        for mode, attributes, asleep, wanted in (
                ("heat", {"preset_mode": "eco", "temperature": 17}, False, "éco"), ("heat", {"preset_mode": "comfort_away"}, False, "absent"),
                ("heat", {"preset_mode": "Frost Guard"}, False, "hors gel"), ("heat", {"preset_mode": "comfort", "temperature": 18}, False, "réglé à 18 °C"),
                ("heat", {"preset_mode": "comfort", "temperature": 20}, False, None), ("heat", {"preset_mode": "recovery", "temperature": 21}, False, None),
                ("heat", {"temperature": 18}, True, None), ("heat", {"temperature": None}, False, None),
                ("off", {"preset_mode": "eco"}, False, None), ("cool", {"preset_mode": "eco"}, False, None), (None, {}, False, None)):
            found = heating(mode, attributes, asleep)
            self.assertEqual(found and found["text"]["fr"], wanted, (mode, attributes))
        self.assertEqual(heating("heat", {"temperature": 63.5}, False, fahrenheit=True)["text"]["en"], "set to 17.5 °C")

    def test_the_level_is_the_same_with_and_without(self):
        eco = heating("heat", {"preset_mode": "eco"}, False)
        plain, marked = level(temperature=17.1, co2=600), level(eco, temperature=17.1, co2=600)
        self.assertEqual((plain["level"], marked["level"]), (2, 2))
        self.assertEqual(words.state(plain)["fr"], "inconfortable, froid")
        self.assertEqual(words.state(marked)["fr"], "inconfortable, froid (éco)")
        self.assertEqual(words.state(level(eco, True, temperature=17.1))["en"], "uncomfortable, cold (eco, nobody there)")

    def test_only_where_it_explains(self):
        eco = heating("heat", {"preset_mode": "eco"}, False)
        self.assertEqual(level(eco, True, temperature=21, co2=600)["marks"], [])
        self.assertEqual([m["key"] for m in level(eco, True, temperature=21, co2=1700)["marks"]], ["nobody"])
        self.assertEqual(level(eco, True, temperature=9, heated=False)["marks"], [])

    def test_the_home_names_first_the_room_nothing_explains(self):
        eco = heating("heat", {"preset_mode": "eco"}, False)
        calm = {"rank": 9, "subject": "nothing", "mood": "calm"}
        rooms = [("Chambre", level(eco, temperature=15.5)), ("Bureau", level(temperature=17.5))]
        self.assertTrue(home_advice([("Bureau", calm)], rooms)["line"]["fr"].startswith("Bureau : inconfortable"))
        rooms[1] = ("Bureau", level(temperature=19))
        self.assertEqual(home_advice([("Bureau", calm)], rooms)["line"]["fr"], "Chambre : très inconfortable, très froid (éco), 15,5 °C.")


if __name__ == "__main__":
    unittest.main()

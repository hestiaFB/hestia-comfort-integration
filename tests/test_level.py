"""The comfort level (engine/level.py): the worst of the temperature and the air, the same limits in every home."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "hestia_comfort"))
from engine import words  # noqa: E402
from engine.house import home_advice  # noqa: E402
from engine.level import Memory, co2_level, judge, letter, score, temperature_level  # noqa: E402

NOW = datetime(2026, 12, 20, 12, 0, tzinfo=timezone.utc)


class Level(unittest.TestCase):
    def test_temperature_limits_awake_and_asleep(self):
        for asleep, cases in ((False, ((15.9, 3), (16, 2), (17.9, 2), (18, 1), (20, 0), (26, 0), (26.1, 1), (28.1, 2), (30.1, 3))),
                              (True, ((12.9, 3), (13, 2), (15, 1), (17, 0), (24, 0), (24.1, 1), (26.1, 2), (28.1, 3)))):
            for value, wanted in cases:
                self.assertEqual(temperature_level(value, asleep)[0], wanted, (value, asleep))
        self.assertEqual(temperature_level(17, False), (2, "cold"))
        self.assertEqual(temperature_level(29, False), (2, "hot"))

    def test_co2_limits_and_their_margin_on_the_way_down(self):
        self.assertEqual([co2_level(v) for v in (999, 1000, 1499, 1500, 2000)], [0, 1, 1, 2, 3])
        self.assertEqual(co2_level(1470, 2), 2)
        self.assertEqual(co2_level(1449, 2), 1)
        self.assertEqual(co2_level(400, 3), 0)

    def test_a_restart_or_a_silent_moment_does_not_change_the_word(self):
        # 28 December: a living room at 20.0 °C went from « acceptable » to « comfortable » because Home Assistant restarted.
        def seen(memory, minutes, **values):
            return judge(memory, NOW + timedelta(minutes=minutes), **values)["level"]
        memory = Memory()
        self.assertEqual([seen(memory, 0, temperature=19.9), seen(memory, 1, temperature=20.1)], [1, 1])
        again = Memory()
        again.load(json.loads(json.dumps(memory.dump())))
        self.assertEqual([seen(again, 3), seen(again, 5, temperature=20.1), seen(again, 6, temperature=20.3)], [None, 1, 0])
        # An hour later, the margin of the last measure says nothing any more.
        late = Memory()
        late.load(memory.dump())
        self.assertEqual(seen(late, 70, temperature=20.1), 0)
        air = Memory()
        self.assertEqual([seen(air, 0, co2=1510), seen(air, 1), seen(air, 2, co2=1460)], [2, None, 2])

    def test_the_humidity_counts_little_and_only_once_it_lasts(self):
        def seen(humidity, lasts=None, temperature=21.0):
            found = judge(Memory(), NOW, temperature=temperature, co2=600, humidity=humidity, humidity_lasts=lasts)
            return found["level"], found["cause"]
        self.assertEqual(seen(85), (0, None))
        self.assertEqual((seen(85, "humid"), seen(68, "humid"), seen(66, "humid")), ((1, "humid"), (1, "humid"), (0, None)))
        self.assertEqual((seen(25, "dry"), seen(34, "dry")), ((1, "dry"), (0, None)))
        self.assertEqual(seen(85, "humid", 17.0), (2, "cold"))
        self.assertEqual(seen(85, "humid", 19.0), (1, "cold"))
        self.assertIsNone(judge(Memory(), NOW, humidity=85, humidity_lasts="humid")["level"])
        found = judge(Memory(), NOW, temperature=21, co2=600, humidity=74.4, humidity_lasts="humid")
        self.assertEqual((words.state(found)["fr"], words.measure(found)["fr"], words.measure(found)["en"]), ("acceptable, air très humide", "74 %", "74%"))

    def test_nobody_is_said_beside_the_level_and_named_last(self):
        found = {**judge(Memory(), NOW, temperature=15.5, co2=600), "nobody": True}
        self.assertEqual(words.state(found)["fr"], "très inconfortable, très froid (personne)")
        self.assertEqual(words.state(found)["en"], "very uncomfortable, very cold (nobody there)")
        calm = [("Bureau", {"rank": 9, "subject": "nothing", "mood": "calm"})]
        rooms = [("Chambre", found, {}), ("Bureau", judge(Memory(), NOW, temperature=17.5), {"about": {"key": "temperature", "value": 17.5}})]
        self.assertTrue(home_advice(calm, rooms)["line"]["fr"].startswith("Bureau : inconfortable"))
        self.assertEqual(home_advice(calm, rooms)["about"]["value"], 17.5)
        self.assertTrue(home_advice(calm, rooms[:1])["line"]["fr"].startswith("Chambre : très inconfortable"))

    def test_the_worst_counts_never_the_mean(self):
        found = judge(Memory(), NOW, temperature=21, co2=2200)
        self.assertEqual((found["level"], found["cause"]), (3, "co2"))
        self.assertEqual(words.state(found)["fr"], "très inconfortable, air très chargé")
        self.assertEqual(words.measure(found)["fr"], "2\u202f200 ppm")
        self.assertEqual(words.measure(found)["en"], "2,200 ppm")

    def test_particles_and_voc_count_once_they_lasted(self):
        memory = Memory()
        self.assertEqual(judge(memory, NOW, temperature=21, pm25=90)["level"], 0)
        self.assertEqual(judge(memory, NOW + timedelta(minutes=19), temperature=21, pm25=90)["level"], 0)
        self.assertEqual(judge(memory, NOW + timedelta(minutes=20), temperature=21, pm25=90)["level"], 3)
        memory = Memory()
        for minutes in (0, 15, 25):
            found = judge(memory, NOW + timedelta(minutes=minutes), temperature=21, voc=900, voc_usual=100)
        # An index nine times its usual is still « acceptable » at most: its scale is its maker's.
        self.assertEqual((found["level"], found["cause"]), (1, "voc"))
        self.assertEqual(judge(Memory(), NOW, temperature=21, voc=900)["level"], 0)

    def test_heavy_smoke_counts_after_five_minutes(self):
        memory, found = Memory(), []
        for minute, pm25 in enumerate((250, 250, 250, 250, 250, 250, 90, 60, 20, 5)):
            found.append(judge(memory, NOW + timedelta(minutes=minute), temperature=21, pm25=pm25)["level"])
        self.assertEqual(found, [0, 0, 0, 0, 0, 3, 3, 2, 1, 0])

    def test_heavy_smoke_that_comes_and_goes_adds_up(self):
        def lived(*values):
            memory = Memory()
            return [judge(memory, NOW + timedelta(minutes=m), temperature=21, pm25=v)["level"] for m, v in enumerate(values)]
        self.assertEqual(lived(180, 160, 140, 120, 60, 70, 130, 110, 90)[-3:], [0, 3, 3])
        # The minutes older than ten no longer count.
        self.assertEqual(max(lived(180, 160, 140, *[20] * 9, 130, 120, 90)), 0)

    def test_the_clock_of_the_particles_survives_a_restart_not_a_long_silence(self):
        memory = Memory()
        for minutes in (0, 10):
            judge(memory, NOW + timedelta(minutes=minutes), temperature=21, pm25=40)
        for silent, level in ((11, 2), (45, 0)):
            again = Memory()
            again.load(memory.dump())
            self.assertEqual(judge(again, NOW + timedelta(minutes=10 + silent), temperature=21, pm25=40)["level"], level)

    def test_an_unheated_room_has_no_level_and_a_missing_measure_is_said(self):
        self.assertEqual((judge(Memory(), NOW, temperature=6, heated=False)["level"]), None)
        silent = judge(Memory(), NOW)
        self.assertEqual((silent["level"], silent["why"]), (None, "silent"))
        found = judge(Memory(), NOW, temperature=21)
        self.assertEqual(found["unmeasured"], ["air"])
        self.assertEqual(words.state(found)["fr"], "confortable, air non mesuré")

    def test_the_letters(self):
        self.assertEqual([letter(x) for x in (100, 85, 84, 70, 55, 40, 39, None)], ["A", "A", "B", "B", "C", "D", "E", None])
        self.assertEqual(score([0, 3]), 55)
        self.assertIsNone(score([]))


if __name__ == "__main__":
    unittest.main()

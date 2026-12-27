"""The day's strip, the night's note and the week's (engine/journal.py), on invented days."""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "hestia_comfort"))
from engine import level, words  # noqa: E402
from engine.household import Sleep  # noqa: E402
from engine.journal import PER_DAY, Journal, RoomNights, from_history, summary  # noqa: E402

BEDROOM = RoomNights(Sleep(), True, True)
LIVING = RoomNights(Sleep(), False, True)


def night(temperature=19.0, co2=800.0, room=BEDROOM, skip=0):
    """The journal of a bedroom after one night, `skip` slots not measured."""
    journal = Journal()
    for n, (day, slot) in enumerate(room.cells("2026-12-20")):
        journal.put(day, slot, [None if n < skip else temperature, None if n < skip else co2, None, None, 50.0], room)
    journal.tidy(date(2026, 12, 20), room)
    return journal


class Nights(unittest.TestCase):
    def test_a_good_night_and_one_with_stale_air(self):
        good = night().nights[0]
        self.assertEqual((good["letter"], good["cause"]), ("A", None))
        self.assertEqual(words.night(good)[0]["fr"], "Air frais, bonne température")
        stale = night(co2=2100.0).nights[0]
        self.assertEqual((stale["letter"], stale["cause"], stale["strong"]), ("E", "co2", True))
        self.assertEqual(words.night(stale)[0]["fr"], "Air renfermé toute la nuit")
        self.assertEqual(words.night(stale)[0]["en"].count("{"), 0)

    def test_a_night_measured_too_little_has_no_note(self):
        self.assertEqual(night(skip=30).nights, [])

    def test_a_night_is_noted_once_and_not_before_its_end(self):
        journal = night()
        journal.tidy(date(2026, 12, 20), BEDROOM)
        self.assertEqual(len(journal.nights), 1)
        early = Journal()
        for day, slot in BEDROOM.cells("2026-12-20")[:-6]:
            early.put(day, slot, [19.0, 800.0, None, None, None], BEDROOM)
        early.tidy(date(2026, 12, 20), BEDROOM)
        self.assertEqual(early.nights, [])

    def test_only_a_bedroom_has_nights(self):
        self.assertEqual(night(room=LIVING).nights, [])


class Days(unittest.TestCase):
    def test_the_humidity_of_two_hours_never_of_a_shower(self):
        journal = Journal()
        for slot, value in enumerate([60] * 6 + [90] * 11 + [65] * 3 + [75] * 14 + [68] * 3 + [66] * 2):
            journal.put("2026-12-20", 60 + slot, [21.0, 600.0, None, None, value], LIVING)
        line = journal.days["2026-12-20"]
        self.assertEqual(line[0][60:99], "0" * 31 + "1" * 6 + "0" * 2)
        self.assertEqual(line[1][91:97], "h" * 6)
        self.assertIsNone(journal.lasting)
        # A night too humid is said, and across midnight.
        damp = Journal()
        for day, slot in BEDROOM.cells("2026-12-20"):
            damp.put(day, slot, [19.0, 800.0, None, None, 78.0], BEDROOM)
        damp.tidy(date(2026, 12, 20), BEDROOM)
        self.assertEqual((damp.nights[0]["cause"], damp.lasting, Journal(damp.dump()).lasting), ("humid", "humid", "humid"))
        self.assertTrue(words.night(damp.nights[0])[0]["fr"].startswith("Air très humide"))

    def test_kept_through_a_restart(self):
        journal = night()
        again = Journal(json.loads(json.dumps(journal.dump())))
        self.assertEqual(again.dump(), journal.dump())

    def test_the_running_room_fills_ten_minutes_at_a_time(self):
        journal, at = Journal(), datetime(2026, 12, 20, 9, 0)
        done = [journal.add(at + timedelta(minutes=n), {"temperature": 21.0, "co2": 1200.0}, False, LIVING) for n in range(12)]
        self.assertEqual(done.index(True), 10)
        self.assertEqual(journal.days["2026-12-20"][0][54], "1")
        self.assertEqual(journal.days["2026-12-20"][1][54], "a")

    def test_an_absence_does_not_count(self):
        journal = Journal()
        journal.put("2026-12-20", 60, [14.0, None, None, None, None], LIVING, away=True)
        self.assertIsNone(summary([("Salon", journal.lines(date(2026, 12, 20)))]))

    def test_other_rules_judge_the_kept_days_again(self):
        # Seen as not heated at first: measured, never judged; nobody at home for a while.
        journal, cold = Journal(), RoomNights(BEDROOM.sleep, True, False)
        history = {(day, slot): [19.0, 1200.0, None, None, 50.0] for day in ("2026-12-18", "2026-12-19", "2026-12-20") for slot in range(144)}
        for (day, slot), values in sorted(history.items()):
            journal.put(day, slot, values, cold, away=day == "2026-12-19" and slot == 80)
        self.assertIsNone(summary([("", journal.lines(date(2026, 12, 20)))]))
        journal.nights = [{"day": "2026-12-10", "letter": "C"}, {"day": "2026-12-20", "letter": "E"}]
        self.assertNotEqual(journal.judged, BEDROOM.rules)
        journal.replay(history, BEDROOM, True)
        journal.tidy(date(2026, 12, 20), BEDROOM)
        self.assertEqual((journal.days["2026-12-19"][0][80], journal.days["2026-12-19"][0][79]), ("x", "1"))
        self.assertEqual([(n["day"], n["letter"]) for n in journal.nights], [("2026-12-20", "B"), ("2026-12-19", "B"), ("2026-12-18", "B"), ("2026-12-10", "C")])
        self.assertEqual(Journal(journal.dump()).judged, BEDROOM.rules)
        # Alone, a room does not repeat its own name.
        self.assertEqual(words.week(summary([("", journal.lines(date(2026, 12, 20)))]))[1]["fr"].count(","), 1)

    def test_the_air_rises_or_falls_against_half_an_hour_ago(self):
        journal, at = Journal(), datetime(2026, 12, 20, 0, 15)
        self.assertIsNone(journal.trend(at, "co2", 900))
        journal.put("2026-12-19", PER_DAY - 2, [21.0, 700.0, 10.0, 100.0, None], LIVING)
        self.assertEqual([journal.trend(at, "co2", v) for v in (800, 790, 600)], ["up", None, "down"])
        self.assertEqual([journal.trend(at, "voc", v, 100) for v in (120, 110, 80)], ["up", None, "down"])
        parts = {"temperature": {"value": 21}, "pm25": {"value": 16}}
        journal.trends(at, parts)
        self.assertEqual((parts["pm25"]["trend"], "trend" in parts["temperature"]), ("up", False))

    def test_a_restart_does_not_forget_since_when_the_smoke_lasts(self):
        journal, at = Journal(), datetime(2026, 12, 20, 0, 5, tzinfo=timezone.utc)
        for day, slot, smoke in (("2026-12-19", PER_DAY - 3, 8.0), ("2026-12-19", PER_DAY - 2, 29.0), ("2026-12-19", PER_DAY - 1, 31.0)):
            journal.put(day, slot, [21.0, 700.0, smoke, 100.0, None], LIVING)
        self.assertEqual((journal.above(at, "pm25", 15), journal.above(at, "pm25", 30), journal.above(at, "pm25", 35)), (2, 1, 0))
        memory = level.Memory()
        self.assertEqual(level.judge(memory, at, temperature=21, pm25=30)["level"], 0)
        level.resume(memory, journal, at, at, 100)
        self.assertEqual(level.judge(memory, at, temperature=21, pm25=30)["level"], 1)
        # Clean again: nothing is kept.
        self.assertEqual(level.judge(memory, at, temperature=21, pm25=5)["level"], 0)

    def test_the_week_names_its_weak_point(self):
        journal = Journal()
        for slot in range(PER_DAY):
            journal.put("2026-12-20", slot, [21.0, 1700.0 if 114 <= slot < 132 else 700.0, None, None, None], LIVING)
        note = summary([("Salon", journal.lines(date(2026, 12, 20)))])
        self.assertEqual(note["weak"], {"room": "Salon", "cause": "co2", "moment": "evening"})
        self.assertEqual(sum(note["shares"]), 100)
        self.assertIn("Salon", words.week(note)[1]["fr"])

    def test_the_history_of_a_new_installation(self):
        start = datetime(2026, 12, 20, 8, 0, tzinfo=timezone.utc)
        rows = {"temperature": [(start, 20.0), (start + timedelta(minutes=5), 22.0), (start + timedelta(minutes=20), None)]}
        found = from_history(rows, start, start + timedelta(hours=1), timezone.utc)
        self.assertEqual(found[("2026-12-20", 48)][0], 21.0)
        self.assertEqual(found[("2026-12-20", 49)][0], 22.0)
        self.assertNotIn(("2026-12-20", 50), found)


if __name__ == "__main__":
    unittest.main()

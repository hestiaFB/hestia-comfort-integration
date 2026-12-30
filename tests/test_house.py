"""The home's advice and its rare notifications (engine/house.py), on invented rooms, minute by minute."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "hestia_comfort"))
from engine.house import House, Outside, Room, Unit, Window  # noqa: E402
from engine.level import HeavySmoke, Memory as LevelMemory, judge  # noqa: E402

START = datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc)
MINUTE = timedelta(minutes=1)


class Home:
    """One or more rooms living minute by minute; what was notified is kept."""

    def __init__(self, start=START):
        self.now, self.house, self.said, self.outside = start, House(), [], {"temperature": 8.0}
        self.heavy = {}

    def room(self, name="Salon", *, open=None, **values):
        values = {"temperature": 21.0, "heated": True, **values}
        level = judge(LevelMemory(), self.now, temperature=values["temperature"], co2=values.get("co2"), pm25=values.get("pm25"), asleep=values.get("asleep", False),
                      heated=values["heated"])
        windows = [] if open is None else [Window(f"{name}.fenetre", "Fenêtre", open, 180, values.pop("sheltered", False))]
        values.pop("sheltered", None)
        heavy = self.heavy.setdefault(name, HeavySmoke())
        heavy.add(values.get("pm25"), self.now)
        return Room(name, name, level, windows=windows, smoky=heavy.since, **values)

    def live(self, minutes, *rooms, **outside):
        """`rooms`: dicts for `room`; the advice at the end."""
        for _ in range(minutes):
            self.now += MINUTE
            found = Outside(self.now, self.now, **{**self.outside, **outside})
            advices = []
            for values in rooms or ({},):
                room = self.room(**values)
                advice, said = self.house.step(Unit(room.id, room.name, [room]), found)
                advices.append(advice)
                self.said += said
        return advices[0] if len(advices) == 1 else advices

    def subjects(self):
        return [n.subject for n in self.said]


class Air(unittest.TestCase):
    def test_a_long_meal_with_everything_closed_is_told_once_then_reminded_twice(self):
        # Christmas 2026: more than 2 000 ppm at the table, and not a word.
        home = Home()
        home.live(9, {"co2": 1600, "open": False})
        self.assertEqual(home.said, [])
        advice = home.live(2, {"co2": 1600, "open": False})
        self.assertEqual(home.subjects(), ["air"])
        self.assertEqual((advice["subject"], advice["gesture"], advice["mood"]), ("air", "open", "action"))
        self.assertIn("1\u202f600 ppm", advice["line"]["fr"])
        self.assertEqual([advice["about"][k] for k in ("key", "value", "level")], ["co2", 1600, 2])
        self.assertEqual(home.said[0].title["fr"], "Salon : aérez")
        advice = home.live(25, {"co2": 2200, "open": False})
        self.assertEqual((len(home.said), advice["mood"]), (1, "urgent"))
        home.live(10, {"co2": 2200, "open": False})
        self.assertEqual(len(home.said), 2)
        home.live(130, {"co2": 2300, "open": False})
        self.assertEqual(len(home.said), 3)
        # Then no more: the card goes on saying it.
        advice = home.live(600, {"co2": 2300, "open": False})
        self.assertEqual((len(home.said), advice["subject"]), (3, "air"))

    def test_never_nothing_to_do_without_the_measure(self):
        home = Home()
        advice = home.live(3, {"co2": 1550, "open": False})
        self.assertEqual(advice["gesture"], "none")
        self.assertIn("ppm", advice["line"]["fr"] + (advice["note"] or {}).get("fr", ""))

    def test_a_bedroom_asleep_and_an_empty_home_are_not_told(self):
        for room, outside in (({"co2": 2600, "asleep": True, "bedroom": True}, {}), ({"co2": 2600}, {"empty": True})):
            home = Home()
            home.live(60, {**room, "open": False}, **outside)
            self.assertEqual(home.said, [])

    def test_two_rooms_loaded_together_say_one_thing(self):
        home = Home()
        home.live(40, {"name": "Salon", "co2": 1700, "open": False}, {"name": "Bureau", "co2": 1700, "open": False})
        self.assertEqual(home.subjects(), ["air"])

    def test_a_habit_stays_on_the_card_and_is_told_again_only_when_worse(self):
        home = Home()
        for day in range(3):
            home.now = START + timedelta(days=day)
            home.live(30, {"co2": 1700, "open": False})
            home.live(5, {"co2": 800, "open": False})
        self.assertEqual(len(home.said), 3)
        home.now = START + timedelta(days=3)
        advice = home.live(30, {"co2": 1700, "open": False})
        self.assertEqual((len(home.said), advice["subject"]), (3, "air"))
        home.live(2, {"co2": 1900, "open": False})
        self.assertEqual(len(home.said), 4)

    def test_it_is_wanted(self):
        home = Home()
        home.live(5, {"co2": 1700, "open": False})
        home.house.want("Salon", "air", Outside(home.now, home.now))
        advice = home.live(60, {"co2": 1700, "open": False})
        self.assertEqual((home.said, advice["subject"]), ([], "nothing"))


class Windows(unittest.TestCase):
    def test_a_door_opened_to_go_through_is_not_an_airing(self):
        home = Home()
        self.assertEqual([home.live(1, {"co2": 700, "open": o})["subject"] for o in (False, True, False, True, True, True)],
                         ["nothing"] * 5 + ["airing"])

    def test_an_airing_from_open_to_close(self):
        home = Home()
        home.live(15, {"co2": 1700, "open": False})
        advice = home.live(1, {"co2": 1650, "open": True})
        self.assertEqual((advice["subject"], advice["gesture"]), ("airing", "keep_open"))
        for co2 in range(1500, 850, -100):
            advice = home.live(1, {"co2": co2, "open": True})
        advice = home.live(3, {"co2": 850, "open": True})
        self.assertEqual((advice["title"]["fr"], advice["gesture"]), ("Vous pouvez refermer", "close"))
        self.assertEqual(home.subjects(), ["air"])

    def test_rain_is_told_twice_at_most_until_the_window_is_closed(self):
        home = Home()
        advice = home.live(1, {"open": True}, raining=True)
        self.assertEqual((advice["title"]["fr"], advice["mood"]), ("Fermez, il pleut", "urgent"))
        home.live(900, {"open": True}, raining=True)
        self.assertEqual(home.subjects().count("rain"), 2)
        home.live(200, {"open": False}, raining=True)
        home.live(1, {"open": True}, raining=True)
        self.assertEqual(home.subjects().count("rain"), 3)

    def test_a_sheltered_window_does_not_take_a_calm_rain(self):
        self.assertNotEqual(Home().live(2, {"open": True, "sheltered": True}, raining=True)["subject"], "rain")

    def test_a_strong_wind_shortens_the_airing_and_never_contradicts_it(self):
        home = Home()
        advice = home.live(12, {"co2": 1800, "open": False}, gust=51)
        self.assertEqual((advice["gesture"], advice["note"]["fr"]), ("open", "Vent fort : quelques minutes suffisent."))
        self.assertIn("Vent fort", home.said[0].message["fr"])
        for co2 in (1700, 1500, 1300, 1150, 1050, 980, 940, 910, 905):
            self.assertEqual(home.live(1, {"co2": co2, "open": True}, gust=51)["title"]["fr"], "Laissez ouvert", co2)
        self.assertEqual(home.live(1, {"co2": 850, "open": True}, gust=51)["title"]["fr"], "Fermez, le vent souffle fort")
        # Still loaded after ten minutes: closing would only bring « Aérez » back.
        home = Home()
        home.live(12, {"co2": 1800, "open": False}, gust=51)
        self.assertNotEqual(home.live(14, {"co2": 1600, "open": True}, gust=51)["subject"], "gust")
        self.assertEqual(home.live(1, {"co2": 1200, "open": True}, gust=51)["subject"], "gust")
        # Opened without being asked to: the wind is said at once.
        self.assertEqual(Home().live(1, {"co2": 1200, "open": True}, gust=51)["subject"], "gust")

    def test_a_storm_waits_then_the_air_is_told(self):
        home = Home()
        advice = home.live(30, {"co2": 2300, "open": False}, gust=70)
        self.assertEqual((advice["title"]["fr"], advice["gesture"], advice["mood"]), ("Attendez que le vent tombe", "none", "calm"))
        self.assertIn("2\u202f300 ppm", advice["line"]["fr"])
        self.assertEqual(home.said, [])
        self.assertEqual(home.live(29, {"co2": 2300, "open": False}, gust=30)["gesture"], "none")
        self.assertEqual(home.live(3, {"co2": 2300, "open": False}, gust=30)["gesture"], "open")
        self.assertEqual(home.subjects(), ["air"])
        # A storm that rises during the airing closes at once.
        home.live(2, {"co2": 2200, "open": True}, gust=50)
        self.assertEqual(home.live(1, {"co2": 2100, "open": True}, gust=65)["subject"], "gust")

    def test_the_wind_around_the_limit_does_not_flicker(self):
        home, seen = Home(), []
        for n in range(40):
            seen.append(home.live(1, {"co2": 700, "open": True}, gust=51 if n // 2 % 2 == 0 else 40)["subject"])
        self.assertEqual(set(seen), {"gust"})
        home.live(31, {"co2": 700, "open": True}, gust=30)
        self.assertNotEqual(home.live(1, {"co2": 700, "open": True}, gust=30)["subject"], "gust")

    def test_loaded_air_under_the_rain(self):
        home = Home()
        advice = home.live(12, {"co2": 1700, "open": False}, raining=True)
        self.assertEqual((advice["title"]["fr"], advice["gesture"]), ("Attendez que la pluie soit passée", "none"))
        self.assertEqual(home.said, [])
        # A window the rain does not reach is named, and never told to close.
        advice = home.live(1, {"co2": 1700, "open": False, "sheltered": True}, raining=True)
        self.assertEqual((advice["gesture"], advice["note"]["fr"]), ("open", "Il pleut : ouvrez « Fenêtre », la pluie ne l’atteint pas."))
        self.assertEqual(home.live(1, {"co2": 1600, "open": True, "sheltered": True}, raining=True)["title"]["fr"], "Laissez ouvert")
        # Very loaded: a few minutes, whatever the rain, then closed.
        home = Home()
        self.assertEqual(home.live(12, {"co2": 2200, "open": False}, raining=True)["note"]["fr"], "Il pleut : quelques minutes suffisent.")
        self.assertEqual(home.live(9, {"co2": 1700, "open": True}, raining=True)["title"]["fr"], "Laissez ouvert")
        self.assertEqual(home.live(2, {"co2": 1300, "open": True}, raining=True)["subject"], "rain")

    def test_very_loaded_air_under_the_rain_does_not_flicker_nor_contradict_itself(self):
        home, seen = Home(), []
        home.live(12, {"co2": 2050, "open": False}, raining=True)
        for n in range(20):
            seen.append(home.live(1, {"co2": 2020 if n // 2 % 2 else 1960, "open": False}, raining=True)["gesture"])
        self.assertEqual(set(seen), {"open"})
        self.assertEqual(home.live(1, {"co2": 1850, "open": False}, raining=True)["gesture"], "none")
        # Opened, and the air hardly moves: closing would bring « Aérez » back.
        home.live(2, {"co2": 2050, "open": False}, raining=True)
        advice = home.live(20, {"co2": 2020, "open": True}, raining=True)
        self.assertEqual((advice["title"]["fr"], advice["note"]["fr"]), ("Laissez ouvert", "Le temps est mauvais : surveillez la fenêtre."))
        self.assertEqual(home.live(2, {"co2": 1390, "open": True}, raining=True)["subject"], "rain")

    def test_the_wind_that_rises_once_the_window_is_open_as_asked(self):
        home = Home()
        home.live(12, {"co2": 1800, "open": False}, gust=20)
        home.live(3, {"co2": 1700, "open": True}, gust=20)
        self.assertEqual(home.live(2, {"co2": 1600, "open": True}, gust=50)["title"]["fr"], "Laissez ouvert")

    def test_never_open_wider_in_a_strong_wind(self):
        for gust, title in ((51, "Laissez ouvert"), (20, "Ouvrez plus grand")):
            home = Home()
            home.live(12, {"co2": 1800, "open": False}, gust=gust)
            self.assertEqual(home.live(20, {"co2": 1780, "open": True}, gust=gust)["title"]["fr"], title)

    def test_smoke_waits_for_the_storm_too(self):
        home = Home()
        self.assertEqual(home.live(25, {"pm25": 90, "open": False}, gust=70)["gesture"], "none")
        self.assertEqual(home.said, [])
        home = Home()
        self.assertEqual(home.live(25, {"pm25": 90, "open": False}, gust=50)["note"]["fr"], "Vent fort : quelques minutes suffisent.")
        self.assertNotEqual(home.live(3, {"pm25": 60, "open": True}, gust=50)["subject"], "gust")

    def test_a_window_forgotten_in_the_cold_but_never_in_an_unheated_garage(self):
        # Issue 116: « Fermez » in a garage nobody heats.
        for heated, told in ((True, ["forgotten"]), (False, [])):
            home = Home()
            home.live(2, {"open": True, "heated": heated}, temperature=2.0)
            home.live(30, {"open": True, "heated": heated, "temperature": 17.0}, temperature=2.0)
            self.assertEqual(home.subjects(), told)

    def test_an_airing_that_still_helps_is_not_forgotten(self):
        home = Home()
        home.live(1, {"open": True, "co2": 2000}, temperature=2.0)
        for n in range(40):
            advice = home.live(1, {"open": True, "co2": 2000 - 20 * n, "temperature": 18.5}, temperature=2.0)
        self.assertNotIn("forgotten", home.subjects())
        self.assertNotEqual(advice["subject"], "forgotten")


class Smoke(unittest.TestCase):
    def test_the_hood_first_and_told_only_from_seventy_five(self):
        home = Home()
        advice = home.live(25, {"name": "Cuisine", "pm25": 50, "kitchen": True, "open": False})
        self.assertEqual((advice["title"]["fr"], advice["gesture"], home.said), ("Mettez la hotte", "hood", []))
        self.assertEqual((advice["about"]["key"], advice["about"]["value"]), ("pm25", 50))
        home.live(25, {"name": "Cuisine", "pm25": 120, "kitchen": True, "open": False})
        self.assertEqual(home.subjects(), ["smoke"])

    def test_heavy_smoke_does_not_wait_twenty_minutes(self):
        # 28 December: a pan that burns, already over when the twenty minutes were.
        kitchen = {"name": "Cuisine", "kitchen": True, "open": False}
        home = Home()
        self.assertEqual(home.live(4, {**kitchen, "pm25": 250})["subject"], "nothing")
        advice = home.live(1, {**kitchen, "pm25": 250})
        self.assertEqual((advice["gesture"], advice["mood"], home.subjects()), ("hood", "urgent", ["smoke"]))
        self.assertIn("4 minutes", advice["line"]["fr"])
        # It falls: still said, less loudly, until it is gone; and never told twice.
        self.assertEqual([home.live(2, {**kitchen, "pm25": v})[k] for v, k in ((60, "mood"), (32, "mood"), (20, "subject"))], ["action", "action", "nothing"])
        self.assertEqual(len(home.said), 1)
        # Under a hood it comes and goes: the minutes add up, and the smoke is told since its beginning.
        home = Home()
        for v in (177, 150, 130, 60, 20, 120):
            self.assertEqual(home.live(1, {**kitchen, "pm25": v})["subject"], "nothing")
        self.assertIn("6 minutes", home.live(1, {**kitchen, "pm25": 110})["line"]["fr"])
        # Over, then a little smoke again: the minutes already told do not bring it back.
        self.assertEqual([home.live(1, {**kitchen, "pm25": v})["subject"] for v in (25, 34, 34)], ["nothing"] * 3)
        # A peak of a few minutes is a meal being cooked.
        home = Home()
        for v in (180, 250, 140, 90, 60, 50):
            self.assertEqual(home.live(1, {**kitchen, "pm25": v})["subject"], "nothing")

    def test_no_window_when_the_outside_is_polluted(self):
        advice = Home().live(25, {"pm25": 50, "open": False}, polluted=True)
        self.assertNotEqual(advice["subject"], "smoke")


class Restart(unittest.TestCase):
    def test_a_restart_does_not_say_it_again(self):
        home = Home()
        home.live(15, {"co2": 1700, "open": False})
        home.live(1, {"co2": 1700, "open": True}, raining=True)
        self.assertEqual(home.subjects(), ["air", "rain"])
        home.house = House.load(json.loads(json.dumps(home.house.dump())))
        home.live(20, {"co2": 1700, "open": True}, raining=True)
        self.assertEqual(home.subjects(), ["air", "rain"])

    def test_the_home_says_the_strongest_of_its_rooms(self):
        home = Home()
        found = home.live(12, {"name": "Salon", "co2": 1700, "open": False}, {"name": "Bureau", "open": True}, raining=True)
        self.assertEqual([a["subject"] for a in found], ["air", "rain"])


if __name__ == "__main__":
    unittest.main()

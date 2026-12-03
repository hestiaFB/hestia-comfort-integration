"""Point of 3 December at home: an urgency not followed stays said, keeps its gesture, and a stove past its set point is
a fact under 26 °C, not « Coupez le poêle »."""
from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "hestia_comfort"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from advisor.board import urgent_decision  # noqa: E402
from advisor.decide import STOVE_LIMIT, Decision, Gesture  # noqa: E402
from advisor.knowing import RoomView, stove_at_its_lowest  # noqa: E402
from advisor.words import act_title, aside_urgent, tip_text  # noqa: E402

from custom_components.hestia_comfort.room.advice import banner_level  # noqa: E402


class UnfollowedUrgencyStaysSaid(unittest.TestCase):
    """7 h 30, the VOC at 498 ppb not followed: « Rien à faire » beside « COV encore élevé (498) : aérer 10 min aiderait »
    contradicted itself. It is now a reminder, orange, with its gesture as title."""

    def test_reminder_is_orange_with_its_pill(self):
        self.assertEqual(banner_level({"regle": "nothing", "geste": "nothing", "famille": "rappel"}),
                         ("action", "Toujours utile"))

    def test_title_is_the_gesture(self):
        self.assertEqual(act_title("open", 10), "Aérez 10 min")
        self.assertIn("498", aside_urgent("voc", 498, "open", 10))


class UrgencyKeepsItsFirstGesture(unittest.TestCase):
    """2 December, 7 h 05 to 8 h 05: the same urgency asked in four different gestures. The first stays while it still
    does at least half of what the best one does."""
    NOTHING, PURIFY, OPEN = Gesture("nothing"), Gesture("purify", 10), Gesture("open", 10)

    def ask(self, purify, before):
        scenarios = {self.NOTHING: {"voc": 10.0, "total": 11.0}, self.OPEN: {"voc": 4.0, "total": 5.0},
                     self.PURIFY: {"voc": purify, "total": purify + 1.2}}
        return urgent_decision(Decision(self.NOTHING, 0.0, "nothing", scenarios), "voc", 420.0, None, before)

    def test_kept_while_it_does_half(self):
        self.assertEqual(self.ask(6.5, None).gesture, self.OPEN)
        self.assertEqual(self.ask(6.5, ("purify", 10)).gesture, self.PURIFY)

    def test_left_when_it_no_longer_does(self):
        self.assertEqual(self.ask(8.0, ("purify", 10)).gesture, self.OPEN)


class StoveWarmsTheHouse(unittest.TestCase):
    """« Coupez le poêle » nearly every evening at 23-24 °C for 21,5 °C: the stove warms the whole house (Frank)."""

    def test_limit(self):
        self.assertEqual(STOVE_LIMIT, 26.0)

    def test_said_as_a_fact(self):
        local = datetime(2026, 12, 2, 20, 0, tzinfo=timezone.utc)
        tip = stove_at_its_lowest(RoomView(local, 45.0, 4.0, stove_idle={"house": 23.8}))[0]
        self.assertEqual(tip_text(tip, "fr"), "23,8 °C : le poêle chauffe toute la maison")
        self.assertEqual(tip_text(tip, "en"), "23.8 °C: the stove is warming the whole house")


class TheHouseFromMaMaison(unittest.TestCase):
    """Socle 1.26: the household size and the whole-house ventilation move the twins' first values only."""

    def test_people_scale_the_sources(self):
        from advisor.physics.airfit import first
        self.assertEqual(first("air"), [0.0, 0.0, 0.036, 0.0, 0.0])
        self.assertAlmostEqual(first("air", people=4)[2], 0.072)
        self.assertAlmostEqual(first("water", people=1)[4], 15.0)
        self.assertAlmostEqual(first("air", people=9)[2], 0.072)  # at most twice the ordinary household

    def test_a_ventilation_doubles_the_leaks(self):
        import math
        from advisor.physics.airfit import first
        self.assertAlmostEqual(first("voc", vented=True)[0], math.log(2.0))
        self.assertEqual(first("voc")[0], 0.0)

    def test_still_untrained_when_started_from_the_house(self):
        from advisor.physics.airfit import first, untrained, values
        twin, flow = values("air", first("air", people=4), 40.0)
        self.assertTrue(untrained({"air": twin, "air_flow": flow, "start": {"air": dict(twin)}}))
        self.assertFalse(untrained({"air": {**twin, "sources": 0.05}, "air_flow": flow, "start": {"air": dict(twin)}}))


class StoveFadesForTheOtherRooms(unittest.TestCase):
    """1 and 2 December at 7 h: the stove at 76 % held six hours for the Chambre M (25,7 °C foreseen at 13 h, 20,8 °C
    measured); it went down at 7 h 15. Followed an hour, then faded over the next."""

    def home(self, power, paths=None):
        from types import SimpleNamespace
        from test_bilan_11_novembre import home_with
        stove = SimpleNamespace(state="heat", attributes={"hvac_action": "heating", "power_percent": power})
        return home_with({}, houses={"climate.poele": 8000.0}, states={"climate.poele": stove}, stove_paths=paths or {})

    def test_held_an_hour_then_faded(self):
        from custom_components.hestia_comfort.advisor_home import STOVE_FADE, STOVE_HELD
        from test_bilan_11_novembre import NOW
        given = self.home(75).house_heat_steps(NOW, 36)
        self.assertEqual(given[:STOVE_HELD], [6000.0] * STOVE_HELD)
        self.assertEqual(given[STOVE_HELD + STOVE_FADE // 2 - 1], 3000.0)
        self.assertEqual(given[STOVE_HELD + STOVE_FADE - 1:], [0.0] * (36 - STOVE_HELD - STOVE_FADE + 1))

    def test_a_long_path_is_not_followed_to_its_end(self):
        from datetime import timedelta
        from custom_components.hestia_comfort.advisor_home import STOVE_FADE, STOVE_HELD
        from test_bilan_11_novembre import NOW
        home = self.home(100, {"climate.poele": (NOW - timedelta(minutes=5), [1.0] * 40)})
        self.assertEqual(sum(home.house_heat_steps(NOW, 36)[STOVE_HELD + STOVE_FADE:]), 0.0)


if __name__ == "__main__":
    unittest.main()

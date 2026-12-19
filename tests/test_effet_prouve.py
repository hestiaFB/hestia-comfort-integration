"""Moteur 3.25.0, one rule: a gesture reaches the banner only when its effect is proven in the room, urgencies included;
otherwise it is a fact in « À savoir » (Frank, 19 December).

At the house, from 6 to 19 December: 49 VOC urgencies in the Salon · Cuisine, at mealtimes; airing there raised the VOC
(−36 forecast, +20 measured over six airings). 29 gestures proposed « À essayer », none tried.
"""
from datetime import datetime, timedelta
import json
from pathlib import Path
import sys
import unittest
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components" / "hestia_comfort"))
from advisor.board import Board, proven_subjects  # noqa: E402
from advisor.proof import PROVEN, REINFORCED, SUPPOSED  # noqa: E402
from advisor.snapshot import replay  # noqa: E402
from advisor.words import unproven_urgent  # noqa: E402

PARIS = ZoneInfo("Europe/Paris")
FIXTURES = Path(__file__).resolve().parent / "fixtures"


def at(hour, minute=0):
    return datetime(2026, 12, 18, hour, minute, tzinfo=PARIS)


def run(board, measures, start, steps, proven):
    found = None
    for k in range(steps):
        found = board.urgent_now(measures, None, None, False, start + timedelta(minutes=5 * k), proven=proven)
    return found


class UrgencyProvenTest(unittest.TestCase):
    def test_a_voc_no_gesture_is_proven_to_lower_is_a_fact(self):
        board = Board()
        self.assertIsNone(run(board, {"voc": 420}, at(19), 6, proven=frozenset({"co2"})))
        self.assertEqual(board.unproven, {"voc": 420})
        # Never put aside either: no « Toujours utile » for an urgency never shown.
        self.assertEqual(board.aside(at(20)), {})

    def test_proven_it_is_an_urgency_as_before(self):
        board = Board()
        self.assertEqual(run(board, {"voc": 420}, at(19), 2, proven=frozenset({"voc"})), ("voc", 420))
        self.assertEqual(board.unproven, {})

    def test_under_its_threshold_nothing_is_said(self):
        board = Board()
        self.assertIsNone(run(board, {"voc": 200}, at(19), 3, proven=frozenset()))
        self.assertEqual(board.unproven, {})

    def test_an_urgency_shown_stops_once_its_proof_is_gone(self):
        board = Board()
        run(board, {"co2": 1500}, at(12), 2, proven=frozenset({"co2"}))
        self.assertIsNone(board.urgent_now({"co2": 1500}, None, None, False, at(12, 15), proven=frozenset()))
        self.assertEqual(board.unproven, {"co2": 1500})

    def test_without_proof_all_subjects_are_taken_as_proven(self):
        self.assertIsNone(proven_subjects(None))
        board = Board()
        self.assertEqual(run(board, {"particles": 40}, at(13), 2, proven=None), ("particles", 40))

    def test_the_subjects_a_window_or_a_device_is_proven_to_lower(self):
        proof = {"voc": SUPPOSED, "co2": PROVEN, "particles": REINFORCED, "purify:particles": PROVEN,
                 "humidity": REINFORCED, "boost:humidity": SUPPOSED}
        self.assertEqual(proven_subjects(proof), frozenset({"co2", "particles"}))

    def test_the_fact_said_in_a_few_words(self):
        self.assertEqual(unproven_urgent("voc", 420), "COV élevé (420) : aérer n'a pas encore montré d'effet ici")
        self.assertEqual(unproven_urgent("co2", 1450), "CO₂ élevé (1\u202f450 ppm) : aérer n'a pas encore montré d'effet ici")
        self.assertEqual(unproven_urgent("humidity", 74, "en"), "Humidity high (74 %): airing has not shown an effect here yet")


class BannerProvenTest(unittest.TestCase):
    """Salon · Cuisine, 5 November at 7 h 26, at the lab: « Aérez 5 min » for the VOC, its effect only reinforced."""

    def snapshot(self, voc):
        snap = json.loads((FIXTURES / "salon-cuisine-5-novembre-7h26.json").read_text(encoding="utf-8"))
        snap["proof"] = {**(snap.get("proof") or {}), "voc": voc}
        return snap

    def test_a_reinforced_effect_no_longer_reaches_the_banner(self):
        decision, words = replay(self.snapshot(REINFORCED))
        self.assertEqual((decision.gesture.kind, decision.rule), ("nothing", "unproven"))

    def test_a_proven_one_does(self):
        decision, words = replay(self.snapshot(PROVEN))
        self.assertEqual(decision.gesture.kind, "open")
        self.assertEqual(words["title"], "Aérez 5 min")


if __name__ == "__main__":
    unittest.main()

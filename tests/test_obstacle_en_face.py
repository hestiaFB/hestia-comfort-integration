"""« Obstacle en face » (issue 93, 4 December): a neighbour's house in front of a south window hides the low winter sun,
not the high summer sun."""
from datetime import datetime
from pathlib import Path
import sys
import unittest
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from custom_components.hestia_comfort.advisor.physics.sunlight import (
    Overhang, facing, hidden, lit_share, sky_share, sun_hours, sun_position, through_windows)
from custom_components.hestia_comfort.room.advice import _overhang

PARIS = ZoneInfo("Europe/Paris")
WHERE = (48.9, 2.3)  # an ordinary French latitude, no real home
WINTER = datetime(2026, 12, 21, 12, 50, tzinfo=PARIS)
SUMMER = datetime(2026, 6, 21, 13, 50, tzinfo=PARIS)
# A house 10 m away, its top 5 m above the sill: about 27° above the horizon.
HOUSE = Overhang(depth=0.0, gap=0.0, height=1.4, obstacle_distance=10, obstacle_rise=5)


class ObstacleInFront(unittest.TestCase):
    def test_the_winter_sun_stays_behind_the_house(self):
        elevation, azimuth = sun_position(WINTER, *WHERE)
        self.assertLess(elevation, HOUSE.obstacle)
        self.assertEqual(lit_share(HOUSE, 180, elevation, azimuth), 0.0)
        self.assertTrue(hidden(HOUSE, 180, elevation, azimuth))
        self.assertFalse(facing(180, elevation, azimuth, HOUSE))
        self.assertTrue(facing(180, elevation, azimuth))  # without it, the sun is on the facade
        alone = through_windows(500, elevation, azimuth, [(2.0, 180, False)])
        behind = through_windows(500, elevation, azimuth, [(2.0, 180, HOUSE)])
        self.assertLess(behind, alone / 4)
        self.assertGreater(behind, 0)  # the sky's light still comes in

    def test_the_summer_sun_passes_over(self):
        elevation, azimuth = sun_position(SUMMER, *WHERE)
        self.assertEqual(lit_share(HOUSE, 180, elevation, azimuth), 1.0)
        self.assertTrue(facing(180, elevation, azimuth, HOUSE))

    def test_a_lower_obstacle_hides_part_of_the_window(self):
        elevation, azimuth = sun_position(WINTER, *WHERE)
        hedge = Overhang(depth=0.0, gap=0.0, height=1.4, obstacle_distance=10, obstacle_rise=3.8)
        self.assertTrue(0.0 < lit_share(hedge, 180, elevation, azimuth) < 1.0)

    def test_an_overhang_and_an_obstacle_add_their_shadows(self):
        elevation, azimuth = sun_position(WINTER, *WHERE)
        roof = Overhang(depth=1.0, gap=0.2, height=1.4)
        both = Overhang(depth=1.0, gap=0.2, height=1.4, obstacle_distance=10, obstacle_rise=3.8)
        self.assertLess(lit_share(both, 180, elevation, azimuth), lit_share(roof, 180, elevation, azimuth))
        self.assertLess(sky_share(both), sky_share(roof))

    def test_the_sun_hours_leave_out_the_hidden_ones(self):
        midnight = datetime(2026, 12, 21, tzinfo=PARIS)
        self.assertTrue(sun_hours(midnight, *WHERE, 180))
        self.assertEqual(sun_hours(midnight, *WHERE, 180, cover=HOUSE), [])

    def test_nothing_changes_without_one(self):
        self.assertIs(_overhang({}, False, 1.4), False)
        self.assertEqual(Overhang().obstacle, 0.0)
        self.assertFalse(hidden(False, 180, 20, 180))
        roof = _overhang({"overhang_depth": 0.8}, False, 1.4)
        self.assertEqual((roof.depth, roof.obstacle), (0.8, 0.0))

    def test_the_window_settings_give_it(self):
        # Frank, 4 December: a simple choice, « Un peu », « Beaucoup », « Presque tout ».
        angles = {key: _overhang({"obstacle": key}, False, 1.4).obstacle for key in ("low", "medium", "high")}
        self.assertEqual({k: round(v) for k, v in angles.items()}, {"low": 15, "medium": 25, "high": 45})
        alone = _overhang({"obstacle": "medium"}, False, 1.4)
        self.assertEqual(alone.depth, 0.0)
        both = _overhang({"sheltered": True, "obstacle": "medium"}, False, 1.4)
        self.assertEqual(both.depth, Overhang().depth)
        self.assertIs(_overhang({"obstacle": "unknown"}, False, 1.4), False)

    def test_each_choice_at_noon_through_the_year(self):
        """« Un peu » hides the winter sun of the morning and evening, « Beaucoup » all of it, « Presque tout » also
        the equinox noon; none of them the June noon."""
        def lit(key, when):
            return lit_share(_overhang({"obstacle": key}, False, 1.4), 180, *sun_position(when, *WHERE))
        self.assertEqual(lit("low", WINTER), 1.0)
        self.assertLess(lit("low", datetime(2026, 12, 21, 10, 0, tzinfo=PARIS)), 0.5)
        self.assertEqual(lit("medium", WINTER), 0.0)
        morning = datetime(2026, 3, 20, 13, 0, tzinfo=PARIS)  # the equinox noon, about 41° high
        self.assertEqual(lit("high", morning), 0.0)
        self.assertGreater(lit("medium", morning), 0.0)
        for key in ("low", "medium", "high"):
            self.assertEqual(lit(key, SUMMER), 1.0)

if __name__ == "__main__":
    unittest.main()

"""The replay's records (advisor_store.py `record`): a line every step, the whole snapshot every quarter of an hour, the
twins once a day unless they change; the past days compressed at night, those over RECORD_DAYS removed."""
from datetime import datetime, timedelta
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from zoneinfo import ZoneInfo

from custom_components.hestia_comfort.advisor_store import RECORD_DAYS, AdvisorFiles

PARIS = ZoneInfo("Europe/Paris")
SNAP = {"format": 1, "twins": {"heat": {"a": 1.0}}, "now": {"air": 20.1, "voc": 120.0}, "coming": [[{"outdoor": 5.0}, 4.1]]}


def lines(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


class RecordTest(unittest.TestCase):
    def setUp(self):
        self.files = AdvisorFiles(tempfile.mkdtemp())
        self.folder = self.files.folder / "releves"
        self.start = datetime(2026, 12, 18, 23, 30, tzinfo=PARIS)

    def write(self, minutes, snap=SNAP):
        self.files.record("salon", self.start + timedelta(minutes=minutes), snap, {"mesures": {"voc": 120.0}},
                          {"famille": "calme"})

    def test_every_step_a_line_the_snapshot_every_quarter_the_twins_once_a_day(self):
        for k in range(7):
            self.write(5 * k)
        day = lines(self.folder / "salon-20261218.jsonl")
        self.assertEqual(len(day), 6)
        self.assertEqual(["instantane" in x for x in day], [True, False, False, True, False, False])
        self.assertNotIn("twins", day[0]["instantane"])
        self.assertEqual(["jumeaux" in x for x in day], [True] + [False] * 5)
        # A new day starts with the twins again, in its own file.
        self.assertIn("jumeaux", lines(self.folder / "salon-20261219.jsonl")[0])

    def test_twins_changed_are_written_again(self):
        self.write(0)
        self.write(5, {**SNAP, "twins": {"heat": {"a": 2.0}}})
        self.assertEqual(lines(self.folder / "salon-20261218.jsonl")[1]["jumeaux"], {"heat": {"a": 2.0}})

    def test_the_night_compresses_the_past_days_and_removes_the_oldest(self):
        self.write(0)
        old = self.folder / f"salon-{(self.start - timedelta(days=RECORD_DAYS + 1)):%Y%m%d}.jsonl.gz"
        old.write_bytes(gzip.compress(b"{}\n"))
        self.files.prune_records(self.start + timedelta(days=1))
        self.assertFalse(old.exists())
        self.assertFalse((self.folder / "salon-20261218.jsonl").exists())
        self.assertEqual(len(lines(self.folder / "salon-20261218.jsonl.gz")), 1)


if __name__ == "__main__":
    unittest.main()

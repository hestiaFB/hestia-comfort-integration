"""The cards' examples (card/preview/exemples.py) follow the engine: same keys as a real room, same words as today's."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "card" / "preview" / "exemples.json"


class Examples(unittest.TestCase):
    def test_the_file_is_what_the_engine_says_today(self):
        before = FILE.read_text(encoding="utf-8")
        try:
            subprocess.run([sys.executable, str(ROOT / "card" / "preview" / "exemples.py")], check=True, capture_output=True)
            self.assertEqual(json.loads(FILE.read_text(encoding="utf-8")), json.loads(before),
                             "python3 card/preview/exemples.py, then npm run validate in card/")
        finally:
            FILE.write_text(before, encoding="utf-8")

    def test_a_view_has_the_keys_of_a_real_room(self):
        source = (ROOT / "custom_components" / "hestia_comfort" / "coordinator.py").read_text(encoding="utf-8")
        body = source[source.index('        view = {"version": VIEW_VERSION'):source.index("        view[\"verdict\"]")]
        # The dict's own keys: four quotes deep in nothing, i.e. outside any inner bracket.
        depth, keys, i = 0, set(), 0
        while i < len(body):
            c = body[i]
            if c in "([{":
                depth += 1
            elif c in ")]}":
                depth -= 1
            elif c == '"' and depth == 1 and (m := re.match(r'"(\w+)":', body[i:])):
                keys.add(m[1])
                i += len(m[0])
                continue
            i += 1
        text = FILE.read_text(encoding="utf-8")
        views = []
        def walk(x):
            if isinstance(x, dict):
                if "level" in x and "advice" in x and "entry_id" in x:
                    views.append(x)
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(json.loads(text))
        self.assertGreater(len(views), 3)
        # What the card does not read may be left out; nothing it is shown may be missing from the real one.
        # `floor`: added for the home's cards (websocket.py).
        lived = {"nights", "night", "today", "week", "verdict", "vmc", "floor"}
        for view in views:
            self.assertEqual(set(view) - keys - lived, set(), view["entry_id"])


if __name__ == "__main__":
    unittest.main()

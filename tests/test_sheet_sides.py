"""« Ma maison » 1.28 (FredM67, issue Énergie 55; Frank, 13 December: « go »): a window takes the exact bearing the sheet
gives its side, before the cover's; Confort hands its own exact angles to the sheet once, never over a measured side."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from homeassistant.helpers import area_registry as ar
from custom_components.hestia_comfort import home_sheet, socle
from tests import test_home_sheet


class PlacedBySheet(unittest.TestCase):
    def test_the_side_s_bearing_comes_from_the_sheet(self):
        facades = [{"side": "S", "azimuth": 172}, {"side": "O"}]
        self.assertEqual(home_sheet.placed({"exposure": "S"}, facades), {"exposure": "S", "azimuth": 172})
        # The sheet leads over an angle typed in Confort for the same side.
        self.assertEqual(home_sheet.placed({"exposure": "S", "azimuth": 190}, facades)["azimuth"], 172)
        # A side the sheet gives without a bearing keeps Confort's own.
        self.assertEqual(home_sheet.placed({"exposure": "O", "azimuth": 262}, facades), {"exposure": "O", "azimuth": 262})
        self.assertEqual(home_sheet.placed({"exposure": "O"}, facades), {"exposure": "O"})
        # A side the sheet does not know: unchanged.
        self.assertEqual(home_sheet.placed({"exposure": "N"}, facades), {"exposure": "N"})

    def test_an_angle_alone_finds_its_side(self):
        self.assertEqual(home_sheet.placed({"azimuth": 185}, [{"side": "S", "azimuth": 172}]), {"exposure": "S", "azimuth": 172})

    def test_one_side_fills_a_window_with_none(self):
        self.assertEqual(home_sheet.placed({"kind": "window"}, [{"side": "SE", "azimuth": 128}]),
                         {"kind": "window", "exposure": "SE", "azimuth": 128})
        self.assertEqual(home_sheet.placed({}, [{"side": "E"}]), {"exposure": "E"})
        # Two sides: the window's own is not guessed.
        self.assertEqual(home_sheet.placed({}, [{"side": "E"}, {"side": "O"}]), {})

    def test_only_the_windows_are_placed(self):
        openings = {"binary_sensor.f": {"exposure": "S"}, "binary_sensor.old": {"exposure": "S"}}
        out = home_sheet.place_openings(openings, ["binary_sensor.f"], [{"side": "S", "azimuth": 170}])
        self.assertEqual(out, {"binary_sensor.f": {"exposure": "S", "azimuth": 170}, "binary_sensor.old": {"exposure": "S"}})
        self.assertEqual(home_sheet.place_openings(openings, ["binary_sensor.f"], []), openings)

    def test_what_confort_gives(self):
        windows = ["a", "b"]
        # A side without a bearing gets Confort's; one with a bearing is never changed.
        self.assertEqual(home_sheet.given_facades([{"side": "S"}, {"side": "O", "azimuth": 265}],
                                                  {"a": {"exposure": "S", "azimuth": 175}, "b": {"exposure": "O", "azimuth": 280}}, windows),
                         [{"side": "S", "azimuth": 175}, {"side": "O", "azimuth": 265}])
        # No side on the sheet: Confort's windows give theirs.
        self.assertEqual(home_sheet.given_facades([], {"a": {"exposure": "S"}, "b": {"azimuth": 92}}, windows),
                         [{"side": "S"}, {"side": "E", "azimuth": 92}])
        # A side the person did not give is not added; an angle that rounds to another side is not given.
        self.assertIsNone(home_sheet.given_facades([{"side": "S"}], {"a": {"exposure": "N", "azimuth": 5}, "b": {"exposure": "S", "azimuth": 210}}, windows))
        self.assertIsNone(home_sheet.given_facades([{"side": "S", "azimuth": 180}], {"a": {"exposure": "S", "azimuth": 175}}, windows))


class SidesFromTheSheet(test_home_sheet.HomeSheetTests.__base__):
    asyncTearDown = test_home_sheet.HomeSheetTests.asyncTearDown
    room = test_home_sheet.HomeSheetTests.room

    async def asyncSetUp(self):
        await test_home_sheet.HomeSheetTests.asyncSetUp(self)
        from custom_components.hestia_comfort.configuration import Configuration
        self.configuration = Configuration(self.hass)
        await self.configuration.load()

    def windowed(self, name, area_id, openings):
        entry = self.room(name, area_id, {})
        self.hass.config_entries.async_update_entry(entry, options={**entry.options, "windows": list(openings), "openings": openings})
        return entry

    def facades(self, home, name):
        return next(r for r in home["rooms"] if r["name"] == name)["facades"]

    async def test_confort_hands_its_angles_over_once_then_follows(self):
        living = self.windowed("Séjour", self.living, {"binary_sensor.baie": {"exposure": "S", "azimuth": 172}})
        bedroom = self.windowed("Chambre", self.bedroom, {"binary_sensor.chambre": {"exposure": "E"}})
        await socle.async_set_room(self.hass, self.bedroom, {"facades": [{"azimuth": 100}]})
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        await self.hass.async_block_till_done()
        home = await socle.async_home(self.hass)
        self.assertEqual(self.facades(home, "Séjour"), [{"side": "S", "azimuth": 172}])
        self.assertTrue(self.configuration.home[home_sheet.SIDES_GIVEN])
        # The sheet's 100° goes to the bedroom's east window.
        self.assertEqual(bedroom.options["openings"]["binary_sensor.chambre"], {"exposure": "E", "azimuth": 100})
        # Then the sheet leads: a new bearing comes back into the room.
        await socle.async_set_room(self.hass, self.living, {"facades": [{"azimuth": 168}]})
        await self.hass.async_block_till_done()
        self.assertEqual(living.options["openings"]["binary_sensor.baie"], {"exposure": "S", "azimuth": 168})

    async def test_a_room_saved_gives_a_new_angle(self):
        await socle.async_set_room(self.hass, self.living, {"facades": [{"side": "S"}, {"side": "O"}]})
        await home_sheet.async_give(self.hass, self.living, {"room": {}, "windows": ["binary_sensor.baie"],
                                                             "openings": {"binary_sensor.baie": {"exposure": "O", "azimuth": 268}}})
        self.assertEqual(self.facades(await socle.async_home(self.hass), "Séjour"), [{"side": "S"}, {"side": "O", "azimuth": 268}])

    async def test_the_save_takes_the_sheet_s_angle(self):
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        await socle.async_set_room(self.hass, self.living, {"facades": [{"azimuth": 175}]})
        await self.hass.async_block_till_done()
        sheet = home_sheet.sheet_rooms(self.hass)[self.living]
        self.assertEqual(sheet["facades"], [{"side": "S", "azimuth": 175}])
        self.assertEqual(home_sheet.place_openings({"w": {"exposure": "S", "azimuth": 200}}, ["w"], sheet["facades"]),
                         {"w": {"exposure": "S", "azimuth": 175}})


if __name__ == "__main__":
    unittest.main()

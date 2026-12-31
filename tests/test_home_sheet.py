"""« Ma maison » (socle 1.25): Confort hands its rooms' size to the sheet once, writes there what the person changes in
Confort, and takes back what the person changes on the sheet."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from homeassistant.config_entries import ConfigEntries, ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar, floor_registry as fr, frame
from custom_components.hestia_comfort import home_sheet, socle
from custom_components.hestia_comfort.configuration import ROOM_NUMBERS


class HomeSheetTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.hass = HomeAssistant(self.temp.name)
        frame.async_setup(self.hass)
        self.hass.config_entries = ConfigEntries(self.hass, {})
        await self.hass.config_entries.async_initialize()
        await fr.async_load(self.hass)
        await ar.async_load(self.hass)
        areas = ar.async_get(self.hass)
        self.living = areas.async_create("Séjour").id
        self.bedroom = areas.async_create("Chambre").id

    async def asyncTearDown(self):
        await self.hass.async_stop()
        self.temp.cleanup()

    def room(self, name, area_id, built):
        entry = ConfigEntry(domain="hestia_comfort", title=name, unique_id=area_id, version=1, minor_version=1, source="user",
                            data={"name": name, "area_id": area_id}, options={"room": built}, discovery_keys={}, subentries_data=[])
        self.hass.config_entries._entries[entry.entry_id] = entry
        return entry

    def test_the_bounds_are_confort_s_own(self):
        self.assertEqual(home_sheet.ROOM_NUMBERS, ROOM_NUMBERS)

    async def test_confort_fills_the_sheet_once_and_never_over_an_answer(self):
        self.room("Séjour", self.living, {"surface": 34, "height": 2.6, "outside": ["S"], "uses": "living"})
        self.room("Chambre", self.bedroom, {"surface": 12})
        await socle.async_set_room(self.hass, self.bedroom, {"surface": 14})
        await home_sheet.async_follow(self.hass, {"vitrage": "double", "murs": "heavy", "journee_vide": {"de": "09:00", "a": "17:00"}})
        home = await socle.async_home(self.hass)
        rooms = {r["name"]: r for r in home["rooms"]}
        self.assertEqual((rooms["Séjour"]["surface"], rooms["Séjour"]["height"], rooms["Séjour"]["sides"]), (34, 2.6, []))
        self.assertEqual(rooms["Séjour"]["from"], "hestia_comfort")
        self.assertEqual(rooms["Chambre"]["surface"], 14)  # the person's answer stays
        self.assertEqual(home["house"], {"vitrage": "double", "murs": "lourds", "occupation": "vide_journee"})
        self.assertEqual(home_sheet.sheet_house(self.hass).get("occupation"), "vide_journee")

    async def test_the_sheet_leads_afterwards(self):
        entry = self.room("Chambre", self.bedroom, {"surface": 12, "uses": "bedroom"})
        await home_sheet.async_follow(self.hass, {})
        await socle.async_set_room(self.hass, self.bedroom, {"surface": 13.5, "height": 2.4})
        await self.hass.async_block_till_done()
        self.assertEqual(entry.options["room"], {"surface": 13.5, "height": 2.4, "uses": "bedroom"})
        # A figure Confort cannot hold stays on the sheet only.
        await socle.async_set_room(self.hass, self.bedroom, {"surface": 300})
        await self.hass.async_block_till_done()
        self.assertEqual(entry.options["room"]["surface"], 13.5)

    async def test_the_sheet_comes_first(self):
        # Socle 1.26 (Frank, 3 December): « si un réglage est dans le socle, utiliser celui-ci ».
        await home_sheet.async_follow(self.hass, {})
        await socle.async_set_house(self.hass, {"vitrage": "triple", "murs": "legers", "annee": "1948_1974",
                                                "travaux": ["combles"]})
        await self.hass.async_block_till_done()
        self.assertEqual(home_sheet.with_sheet(self.hass, {}), {"vitrage": "triple", "murs": "wood", "isolation": "moyenne"})
        self.assertEqual(home_sheet.with_sheet(self.hass, {"vitrage": "double", "volet": "manual"}),
                         {"vitrage": "triple", "murs": "wood", "isolation": "moyenne", "volet": "manual"})
        # What Confort held stays only where the sheet is silent.
        self.assertEqual(home_sheet.with_sheet(self.hass, {"isolation": "peu"})["isolation"], "moyenne")
        await socle.async_set_house(self.hass, {"dpe": "B"})
        await self.hass.async_block_till_done()
        self.assertEqual(home_sheet.with_sheet(self.hass, {})["isolation"], "bien")

    def test_what_the_sheet_does_not_know_is_not_said(self):
        self.assertEqual(home_sheet.from_sheet({}), {})
        self.assertEqual(home_sheet.from_sheet({"annee": "apres_2012"}), {"isolation": "bien"})
        self.assertEqual(home_sheet.from_sheet({"dpe": "G", "annee": "apres_2012"}), {"isolation": "peu"})
        self.assertEqual(home_sheet.from_sheet({"ventilation": "double_flux", "habitants": 4}),
                         {"ventilation": "double_flux", "habitants": 4})

    async def test_a_room_saved_in_confort_writes_the_sheet(self):
        await home_sheet.async_give(self.hass, self.living, {"room": {"surface": 30, "height": 2.5}})
        living = next(r for r in (await socle.async_home(self.hass))["rooms"] if r["name"] == "Séjour")
        self.assertEqual((living["surface"], living["height"], living["from"]), (30, 2.5, "hestia_comfort"))
        await home_sheet.async_give(self.hass, None, {"room": {"surface": 30}})  # a room without an area: nothing
        await home_sheet.async_give(self.hass, "gone", {"room": {"surface": 30}})  # never fails the save


class OpenRoomsFromTheSheet(HomeSheetTests.__base__):
    """Socle 1.27 (Frank, 3 December: « nettoyer leur propre fiche pour enlever les doublons »): the rooms open onto
    each other and the heating come from « Ma maison »; Confort's own link stays only for a room the sheet does not know."""

    asyncTearDown = HomeSheetTests.asyncTearDown
    room = HomeSheetTests.room

    async def asyncSetUp(self):
        await HomeSheetTests.asyncSetUp(self)
        from custom_components.hestia_comfort.configuration import Configuration
        self.kitchen = ar.async_get(self.hass).async_create("Cuisine").id
        self.configuration = Configuration(self.hass)
        await self.configuration.load()

    def linked(self, name, area_id, open_to=(), heated=True, built=None):
        entry = self.room(name, area_id, built or {})
        self.hass.config_entries.async_update_entry(entry, options={**entry.options, "open_to": list(open_to), "heated": heated})
        return entry

    async def test_confort_hands_its_links_over_once(self):
        living = self.linked("Séjour", self.living)
        kitchen = self.linked("Cuisine", self.kitchen, open_to=[living.entry_id])
        bedroom = self.linked("Chambre", self.bedroom, heated=False)
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        rooms = {r["name"]: r for r in (await socle.async_home(self.hass))["rooms"]}
        self.assertEqual(rooms["Cuisine"]["open_to"], self.living)
        self.assertFalse(rooms["Chambre"]["heated"])
        self.assertTrue(self.configuration.home[home_sheet.GIVEN])
        self.assertEqual(self.configuration.volume(kitchen.entry_id), [living.entry_id])
        self.assertEqual(self.configuration.volume(bedroom.entry_id), [])

    async def test_the_sheet_leads_the_links_afterwards(self):
        living = self.linked("Séjour", self.living)
        kitchen = self.linked("Cuisine", self.kitchen, open_to=[living.entry_id])
        bedroom = self.linked("Chambre", self.bedroom)
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        # Separated on the sheet: Confort's old link no longer joins them, and is never handed over again.
        await socle.async_set_room(self.hass, self.kitchen, {"open_to": None})
        await self.hass.async_block_till_done()
        self.assertEqual(self.configuration.volume(kitchen.entry_id), [])
        # The room's heating, and a link on the sheet only: Confort follows.
        await socle.async_set_room(self.hass, self.bedroom, {"heated": False})
        await self.hass.async_block_till_done()
        self.assertIs(bedroom.options["heated"], False)
        await socle.async_set_room(self.hass, self.bedroom, {"open_to": self.living})
        await self.hass.async_block_till_done()
        self.assertEqual(self.configuration.volume(living.entry_id), [bedroom.entry_id])
        self.assertIs(bedroom.options["heated"], True)  # heated as the room it opens onto
        self.hass.data.pop(home_sheet.FOLLOWING)
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        self.assertIsNone(next(r for r in (await socle.async_home(self.hass))["rooms"] if r["name"] == "Cuisine")["open_to"])

    async def test_a_kitchen_without_radiator_does_not_cool_its_living_room(self):
        # The living room opens onto the kitchen: on the sheet, it takes the kitchen's heating.
        kitchen = self.linked("Cuisine", self.kitchen, heated=False)
        living = self.linked("Séjour", self.living, open_to=[kitchen.entry_id])
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        self.assertIsNot(living.options["heated"], False)
        # The kitchen shares that air: it is judged as heated too.
        self.assertIs(kitchen.options["heated"], True)

    async def test_a_space_wrongly_not_heated_is_mended_once(self):
        kitchen = self.linked("Cuisine", self.kitchen, heated=False)
        living = self.linked("Séjour", self.living, heated=False)
        self.hass.config_entries.async_update_entry(living, options={**living.options, "sources": {"heating": "climate.sejour"}})
        await socle.async_set_room(self.hass, self.living, {"open_to": self.kitchen})
        await socle.async_set_room(self.hass, self.kitchen, {"heated": False})
        self.configuration.home = {**self.configuration.home, home_sheet.GIVEN: True}
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        self.assertIs(living.options["heated"], True)
        self.assertIs(kitchen.options["heated"], True)
        # Said again by the person, it stays.
        await socle.async_set_room(self.hass, self.kitchen, {"heated": False})
        self.hass.data.pop(home_sheet.FOLLOWING)
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        await self.hass.async_block_till_done()
        self.assertIs(living.options["heated"], False)

    async def test_a_room_the_sheet_does_not_know_keeps_confort_s_link(self):
        living = self.linked("Séjour", self.living)
        hall = self.linked("Entrée", None, open_to=[living.entry_id])
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        self.assertEqual(self.configuration.volume(living.entry_id), [hall.entry_id])

    async def test_one_air_one_volume_from_the_sheet(self):
        await home_sheet.async_follow(self.hass, {}, self.configuration)
        await socle.async_set_room(self.hass, self.living, {"surface": 40, "height": 2.5})
        await socle.async_set_room(self.hass, self.kitchen, {"open_to": self.living})
        await self.hass.async_block_till_done()
        self.assertEqual(home_sheet.space_volume(self.hass, [self.living, self.kitchen]), 100)
        # Not the same rooms as the sheet's space: Confort adds up its own.
        self.assertIsNone(home_sheet.space_volume(self.hass, [self.living]))
        self.assertIsNone(home_sheet.space_volume(self.hass, [self.living, None]))

"""Who says that the home is empty: the alarm, the people, and only then the weekday hours (issue 118)."""
from datetime import datetime
import unittest

from homeassistant.helpers import entity_registry as er

from custom_components.hestia_comfort.configuration import get_configuration
from custom_components.hestia_comfort.coordinator import ComfortCoordinator
from custom_components.hestia_comfort.engine import people
from custom_components.hestia_comfort.home_sheet import SHEET_HOUSE
from custom_components.hestia_comfort.room.presence import PANELS
from tests.test_ha_adapter import AdapterFixture

NOON, EVENING = datetime(2026, 12, 30, 12, 0), datetime(2026, 12, 30, 20, 0)  # a Wednesday
PANEL = "alarm_control_panel.maison"


class Presence(AdapterFixture):
    async def asyncSetUp(self):
        await super().asyncSetUp()
        self.config = await get_configuration(self.hass)
        self.config.home = {**self.config.home, "foyer": {"journee_vide": {"de": "08:30", "a": "17:30"}}}

    def add_panel(self, platform, name, unique_id):
        er.async_get(self.hass).async_get_or_create("alarm_control_panel", platform, unique_id, suggested_object_id=name)
        self.hass.data.pop(PANELS, None)

    def empty(self, local=NOON, alarm=None, **persons):
        if alarm:
            self.hass.states.async_set(PANEL, alarm)
        for name, state in persons.items():
            self.hass.states.async_set(f"person.{name}", state)
        coordinator = ComfortCoordinator(self.hass, self.entry)
        coordinator.home_configuration = self.config
        return coordinator.home_empty(local)

    async def test_the_weekday_hours_speak_only_when_nothing_else_does(self):
        self.assertTrue(self.empty())
        self.assertFalse(self.empty(EVENING))
        self.assertFalse(self.empty(ana="home"))
        self.assertTrue(self.empty(EVENING, ana="not_home"))

    async def test_the_sheet_says_whether_the_weekdays_are_empty_and_confort_the_hours(self):
        def sheet(occupation):
            self.hass.data[SHEET_HOUSE] = {"occupation": occupation} if occupation else {}
        sheet("vide_journee")
        self.assertTrue(self.empty())
        for occupied in ("teletravail", "toujours"):
            sheet(occupied)
            self.assertFalse(self.empty(), occupied)
        # Hours never set in Confort: the usual ones.
        self.config.home = {**self.config.home, "foyer": {}}
        sheet("vide_journee")
        self.assertTrue(self.empty())
        self.assertFalse(self.empty(EVENING))
        self.assertFalse(self.empty(ana="home"))
        sheet(None)
        self.assertFalse(self.empty())

    async def test_an_alarm_disarmed_or_for_the_night_means_someone_is_there(self):
        self.config.home["alarm"] = PANEL
        for state in ("disarmed", "armed_night", "armed_home"):
            self.assertFalse(self.empty(alarm=state), state)
        for state in ("armed_away", "armed_vacation"):
            self.assertTrue(self.empty(EVENING, alarm=state), state)
        # An alarm that no longer answers says nothing: the hours speak again.
        self.assertTrue(self.empty(alarm="unavailable"))

    async def test_an_alarm_forgotten_does_not_hide_that_everyone_left(self):
        self.config.home["alarm"] = PANEL
        self.assertTrue(self.empty(EVENING, "disarmed", ana="not_home", leo="Bureau"))
        self.assertFalse(self.empty(EVENING, "disarmed", ana="not_home", leo="unknown"))
        self.assertFalse(self.empty(EVENING, "disarmed", ana="not_home", leo="home"))

    async def test_aegis_is_an_extension_like_alarmo_read_for_the_whole_home(self):
        read = lambda: self.config.snapshot()["home"]["alarm_read"]
        self.assertIsNone(read())
        # A group armed does not say that the home is empty; an unknown brand is not read by itself.
        self.add_panel("aegis_ajax", "etage", "aegis_ajax_alarm_1_group_2")
        self.add_panel("other_brand", "bureau", "x")
        self.assertIsNone(read())
        self.add_panel("aegis_ajax", "maison", "aegis_ajax_alarm_1")
        self.assertEqual(read(), PANEL)
        self.assertFalse(self.empty(alarm="disarmed"))
        await self.config.set_extension("aegis_ajax", False)
        self.assertIsNone(read())
        self.assertTrue(self.empty(alarm="disarmed"))
        await self.config.set_extension("aegis_ajax", True)
        # Both: Alarmo is read, Aegis once Alarmo is off.
        self.add_panel("alarmo", "alarmo", "alarmo")
        self.assertEqual(read(), "alarm_control_panel.alarmo")
        await self.config.set_extension("alarmo", False)
        self.assertEqual(read(), PANEL)

    async def test_the_panel_knows_when_the_people_speak(self):
        self.assertFalse(self.config.snapshot()["home"]["people"])
        self.hass.states.async_set("person.ana", "unknown")
        self.assertFalse(self.config.snapshot()["home"]["people"])
        self.hass.states.async_set("person.ana", "not_home")
        self.assertTrue(self.config.snapshot()["home"]["people"])

    def test_the_alarm_wins_over_the_people_only_when_armed_away(self):
        self.assertIs(people.occupied(people.alarm("armed_away"), True), False)
        self.assertIsNone(people.occupied(None))


if __name__ == "__main__":
    unittest.main()

"""« Ma maison » (socle 1.25): Confort hands over what it knows once, then follows the sheet.

The sheet (hestia-ecosysteme, socle.py) is the one place for a room's surface and ceiling height. At start, Confort fills
what the sheet lacks from its rooms and its « Votre maison » (never over an answer); what the person changes in a
Confort room is written to the sheet (configuration.py, save); what the person changes on the sheet comes back into the
room, which its own update listener then reloads. A value the sheet does not give leaves the room's own: Confort keeps
working alone. The window sides are not exchanged: Confort's « Murs qui donnent dehors » are walls, not windows.
"""
import logging

from homeassistant.helpers.dispatcher import async_dispatcher_connect

from . import socle
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)
FOLLOWING = f"{DOMAIN}_home_sheet"
# Confort's room numbers and their bounds (configuration.ROOM_NUMBERS): a sheet value outside them stays on the sheet.
ROOM_NUMBERS = {"surface": (2, 200), "height": (1.8, 8)}
WALLS = {"heavy": "lourds", "wood": "legers"}


def linked_rooms(hass):
    """Each Confort room tied to a Home Assistant area, with its settings."""
    for entry in hass.config_entries.async_entries(DOMAIN):
        config = {**entry.data, **entry.options}
        if not entry.data.get("home") and config.get("area_id"):
            yield entry, config


def room_values(config):
    """What a Confort room says of its size, for the sheet."""
    built = config.get("room") or {}
    return {key: built[key] for key in ROOM_NUMBERS if built.get(key) is not None}


async def async_follow(hass, foyer):
    """Once per start: hand over, then listen to the sheet."""
    if hass.data.get(FOLLOWING):
        return
    hass.data[FOLLOWING] = True
    try:
        house = {"vitrage": foyer.get("vitrage"), "murs": WALLS.get(foyer.get("murs"))}
        rooms = {config["area_id"]: room_values(config) for _, config in linked_rooms(hass)}
        await socle.async_seed_home(hass, DOMAIN, house=house, rooms=rooms)
        await async_take(hass)
    except Exception:  # noqa: BLE001 - the sheet never keeps a room from starting
        _LOGGER.warning("Fiche « Ma maison » non reprise", exc_info=True)

    async def heard():
        await async_take(hass)

    async_dispatcher_connect(hass, socle.SIGNAL_HOME, heard)


async def async_take(hass):
    """The sheet's surface and height into each linked room that differs (its update listener reloads it)."""
    try:
        home = await socle.async_home(hass)
    except Exception:  # noqa: BLE001
        _LOGGER.warning("Fiche « Ma maison » illisible", exc_info=True)
        return
    sheet = {room["area_id"]: room for room in home["rooms"] if room.get("area_id")}
    for entry, config in list(linked_rooms(hass)):
        room = sheet.get(config["area_id"])
        if not room:
            continue
        built = dict(config.get("room") or {})
        wanted = {**built, **{key: room[key] for key, (low, high) in ROOM_NUMBERS.items()
                              if isinstance(room.get(key), (int, float)) and low <= room[key] <= high}}
        if wanted != built:
            hass.config_entries.async_update_entry(entry, options={**entry.options, "room": wanted})


async def async_give(hass, area_id, config):
    """A room saved in Confort: its size goes to the sheet, which stays the one figure."""
    values = room_values(config)
    if not area_id or not values:
        return
    try:
        await socle.async_set_room(hass, area_id, values, source=DOMAIN)
    except Exception:  # noqa: BLE001 - saving the room never fails for the sheet
        _LOGGER.warning("Fiche « Ma maison » non mise à jour pour %s", area_id, exc_info=True)

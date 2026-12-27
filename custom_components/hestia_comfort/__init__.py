"""Read selected Home Assistant observations; never register equipment services.

The one exception is the coloured light chosen in the hub (« Lumières », light_driver.py), and only under its safeguards."""
from homeassistant.const import Platform
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store

from .const import DOMAIN
from .coordinator import ComfortCoordinator
from .websocket import async_setup_websocket
from .configuration import get_configuration
from .panel import CARD_URL, async_setup_panel
from .socle import async_remove_card
from .air_references import apply_air_references, apply_freshness
from .api import API_KEY, HestiaComfortApi
from .entities import async_clean, home_clean
from .domain_migration import async_setup_migration
from . import home_sheet
from .marketplace_link import async_setup_marketplace_link
from .light_driver import async_start_lights

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass, config):
    # A home installed under the former technical name is carried over: its files now, the rest once Home Assistant has started.
    await async_setup_migration(hass)
    # What Hestia Confort publishes for the other bricks (the rooms).
    hass.data.setdefault(API_KEY, HestiaComfortApi(hass))
    async_setup_websocket(hass)
    # After the change of name, the Marketplace may no longer follow Hestia Confort: a repair says so and mends it.
    async_setup_marketplace_link(hass)
    configuration = await get_configuration(hass)
    await async_setup_panel(hass)
    await async_start_lights(hass, configuration)
    return True


async def async_setup_entry(hass, entry):
    configuration = await get_configuration(hass)
    await async_setup_panel(hass)
    # « Ma maison » (socle 1.25): what Confort knows goes to the sheet once, then the sheet leads.
    await home_sheet.async_follow(hass, configuration.home.get("foyer") or {}, configuration)
    if entry.data.get("home"):
        # « Mon logement »: the whole home's gesture and colour, for a light or a notification.
        home_clean(hass, entry)
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
        return True
    apply_air_references(hass, entry)
    apply_freshness(hass, entry)
    read = entry.options
    coordinator = ComfortCoordinator(hass, entry)
    await coordinator.async_start()
    entry.runtime_data = coordinator
    # « Situation » and « Geste » replaced, a room now in a shared air: what this entry no longer provides goes.
    async_clean(hass, entry, coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_reload))
    if entry.options != read:
        # « Ma maison » changed the room while it was starting, before anybody listened (the lab, 27 December).
        hass.config_entries.async_schedule_reload(entry.entry_id)
    for kind in OLD_STORES:
        await Store(hass, 1, f"{DOMAIN}.{kind}.{entry.entry_id}").async_remove()
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


# What a room keeps of its own in `.storage`: its journal, and what the 3.x engines left (removed at the first start too).
OLD_STORES = ("learning", "twin", "feedback", "advisor")
ROOM_STORES = ("journal", *OLD_STORES)


async def async_remove_entry(hass, entry):
    """A room removed takes its files with it (PLAN-OPTIMISATION.md, point 17: they stayed in `.storage` before); with the
    last room gone, the card's dashboard resource goes too."""
    for kind in ROOM_STORES:
        await Store(hass, 1, f"{DOMAIN}.{kind}.{entry.entry_id}").async_remove()
    if not [e for e in hass.config_entries.async_entries(DOMAIN) if e.entry_id != entry.entry_id]:
        await async_remove_card(hass, CARD_URL)


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)

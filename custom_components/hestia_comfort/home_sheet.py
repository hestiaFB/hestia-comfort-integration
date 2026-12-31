"""« Ma maison » (socle 1.25): Confort hands over what it knows once, then follows the sheet.

The sheet (hestia-ecosysteme, socle.py) is the one place for a room's surface and ceiling height. At start, Confort fills
what the sheet lacks from its rooms and its « Votre maison » (never over an answer); what the person changes in a
Confort room is written to the sheet (configuration.py, save); what the person changes on the sheet comes back into the
room, which its own update listener then reloads. A value the sheet does not give leaves the room's own: Confort keeps
working alone. Confort's « Murs qui donnent dehors » are walls, not windows: they are not exchanged.

Socle 1.26 (Frank, 3 December: « supprimons les doublons, si un réglage est dans le socle, utiliser celui-ci »): the
sheet's glazing, walls, ventilation and household size, and an insulation drawn from its energy label, else its year and
its insulation work, come before what Confort's « Votre maison » held (`with_sheet`). Confort no longer asks them; what
it held before is only a fallback while the sheet does not say.

Socle 1.27 (Frank, 3 December: « nettoyer leur propre fiche pour enlever les doublons »): the rooms open onto each
other, and whether a room is heated, are the sheet's too. Once, Confort hands over its own « Même air » links and its
rooms marked not heated (never over a link the sheet already has); then a room the sheet knows shares its air with the
rooms of its space (`partners`) and takes its heating from the sheet. A room the sheet does not know (no Home Assistant
area) keeps Confort's own links: the fallback while the sheet does not say.

Socle 1.28 (FredM67, issue Énergie 55; Frank, 13 December: « go »): the sheet knows each room's window sides, with their
exact bearing in degrees when the person gave it. A window on a side the sheet gives a bearing for takes that bearing
(`placed`), which then comes before the cover's; a window with no side, in a room the sheet gives one side only, takes
that side. Once, Confort hands over the exact angles it held (`given_facades`), never over a side the sheet already
measured; a room saved later gives its new angles the same way. A side the sheet does not know keeps Confort's own.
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
SHEET_WALLS = {v: k for k, v in WALLS.items()}
SHEET_HOUSE = f"{DOMAIN}_sheet_house"
# The sheet's rooms as Confort reads them (socle 1.27), by Home Assistant area: {area_id: {space, heated, surface,
# height, linked}}, and its spaces by id: {id: {area_ids, surface, height}}.
SHEET_ROOMS = f"{DOMAIN}_sheet_rooms"
SHEET_SPACES = f"{DOMAIN}_sheet_spaces"
# Set in Confort's home settings once its own links and unheated rooms went to the sheet: never handed over twice, so
# that a link taken off the sheet stays off.
GIVEN = "sheet_given"
# Set once the open spaces wrongly given as not heated were put right (`async_mend_spaces`).
SPACES_MENDED = "sheet_spaces_mended"
# Set once Confort's exact window angles went to the sheet (socle 1.28).
SIDES_GIVEN = "sheet_sides_given"
DEFAULT_HEIGHT = 2.5
# The hours a home « vide en journée » is empty, until the person says its own.
EMPTY_HOURS = {"de": "08:30", "a": "17:30"}
# The sheet's answers to Confort's insulation (engine/feel.py): the energy label first, else the year built, one step
# better with insulation work on the roof or the walls.
LABEL_INSULATION = {"A": "bien", "B": "bien", "C": "bien", "D": "moyenne", "E": "moyenne", "F": "peu", "G": "peu"}
YEAR_INSULATION = {"avant_1948": "peu", "1948_1974": "peu", "1975_2000": "moyenne", "2001_2012": "bien", "apres_2012": "bien"}
BETTER = {"peu": "moyenne", "moyenne": "bien", "bien": "bien"}


def from_sheet(house: dict) -> dict:
    """What the sheet's house answers of what Confort keeps: {vitrage, murs, isolation, occupation…}, only what it knows.
    The 4.0 engine reads the occupation only; the others wait for the summer's advice and are shown nowhere."""
    out = {}
    if house.get("vitrage") in ("simple", "double", "triple"):
        out["vitrage"] = house["vitrage"]
    if house.get("murs") in SHEET_WALLS:
        out["murs"] = SHEET_WALLS[house["murs"]]
    insulation = LABEL_INSULATION.get(house.get("dpe"))
    if insulation is None and house.get("annee") in YEAR_INSULATION:
        insulation = YEAR_INSULATION[house["annee"]]
        if {"combles", "murs"} & set(house.get("travaux") or ()):
            insulation = BETTER[insulation]
    if insulation is not None:
        out["isolation"] = insulation
    if house.get("ventilation") in ("aucune", "simple_flux", "double_flux"):
        out["ventilation"] = house["ventilation"]
    if isinstance(house.get("habitants"), int) and house["habitants"] > 0:
        out["habitants"] = house["habitants"]
    if house.get("occupation") in ("vide_journee", "teletravail", "toujours"):
        out["occupation"] = house["occupation"]
    return out


def empty_hours(hass, foyer: dict | None) -> dict | None:
    """The weekday hours the home is empty, {de, a}, or None: the sheet says whether it is (« En semaine, la maison
    est… »), Confort only keeps the hours. A sheet that does not say leaves Confort's own answer of before."""
    hours, said = (foyer or {}).get("journee_vide"), sheet_house(hass).get("occupation")
    if said is None:
        return hours
    return (hours or dict(EMPTY_HOURS)) if said == "vide_journee" else None


def sheet_house(hass) -> dict:
    """What the sheet says of the house for Confort, as last read (`from_sheet`)."""
    return dict((getattr(hass, "data", None) or {}).get(SHEET_HOUSE) or {})


def with_sheet(hass, foyer: dict | None) -> dict:
    """Confort's household settings, the sheet's answers first: what Confort held is kept only where the sheet is silent."""
    return {**(foyer or {}), **sheet_house(hass)}


def sheet_rooms(hass) -> dict:
    """The sheet's rooms by area, as last read; empty while it is not read."""
    return dict((getattr(hass, "data", None) or {}).get(SHEET_ROOMS) or {})


def partners(hass, area_id) -> set | None:
    """The areas sharing this area's space on the sheet, itself left out; None when the sheet does not know the area."""
    rooms = sheet_rooms(hass)
    if not area_id or area_id not in rooms:
        return None
    space = rooms[area_id]["space"]
    return {other for other, room in rooms.items() if room["space"] == space and other != area_id}


def space_volume(hass, area_ids, height=None) -> float | None:
    """One air's volume from the sheet (m³): the space holding exactly these areas, with its surface said; else None."""
    rooms, spaces = sheet_rooms(hass), (getattr(hass, "data", None) or {}).get(SHEET_SPACES) or {}
    keys = {rooms[a]["space"] for a in area_ids if a in rooms}
    if len(keys) != 1 or len(rooms) == 0 or any(a not in rooms for a in area_ids):
        return None
    space = spaces.get(next(iter(keys)))
    if not space or not space.get("surface") or set(space["area_ids"]) != set(area_ids):
        return None
    return round(space["surface"] * (space.get("height") or height or DEFAULT_HEIGHT), 1)


def read_rooms(home: dict) -> tuple[dict, dict]:
    """The sheet's view (socle.async_home) as Confort keeps it: its rooms by area, its spaces by id. An older socle
    without spaces gives each room a space of its own."""
    rooms = {}
    for room in home.get("rooms") or ():
        if room.get("area_id"):
            rooms[room["area_id"]] = {"space": room.get("space") or room["id"], "heated": room.get("heated", True) is not False,
                                      "surface": room.get("surface"), "height": room.get("height"),
                                      "linked": bool(room.get("open_to")), "facades": facades_of(room)}
    spaces = {s["id"]: {"area_ids": list(s.get("area_ids") or ()), "surface": s.get("surface"), "height": s.get("height")}
              for s in home.get("spaces") or () if isinstance(s, dict) and s.get("id")}
    return rooms, spaces


def facades_of(room: dict) -> list:
    """The sheet room's window sides, each {side} and its {azimuth} when known; an older socle gives only `sides`."""
    facades = room.get("facades")
    if facades is None:
        facades = [{"side": s} for s in room.get("sides") or ()]
    return [dict(f) for f in facades if isinstance(f, dict) and f.get("side") in socle.FACADES]


def side_of(azimuth) -> str | None:
    """The nearest of the eight points to a bearing in degrees."""
    if isinstance(azimuth, bool) or not isinstance(azimuth, (int, float)):
        return None
    return socle.FACADES[round(azimuth / 45) % 8]


def window_side(meta: dict) -> str | None:
    """The side a window faces: its exposure, else the nearest point to its exact angle."""
    exposure = (meta or {}).get("exposure")
    return exposure if exposure in socle.FACADES else side_of((meta or {}).get("azimuth"))


def placed(meta: dict, facades: list) -> dict:
    """One window as the sheet places it: the bearing of its side when the sheet gives one, its side when the room has
    only one and the window none. Unchanged when the sheet says nothing of it."""
    meta = dict(meta or {})
    side = window_side(meta)
    if side is None:
        if len(facades) != 1:
            return meta
        side = meta["exposure"] = facades[0]["side"]
    found = next((f for f in facades if f["side"] == side), None)
    if found and found.get("azimuth") is not None:
        meta["exposure"] = side
        meta["azimuth"] = found["azimuth"]
    return meta


def place_openings(openings: dict, windows, facades: list) -> dict:
    """The room's windows placed by the sheet (`placed`); the openings that are not windows are left as they are."""
    if not facades:
        return dict(openings or {})
    out = dict(openings or {})
    for entity_id in windows or ():
        before = out.get(entity_id) or {}
        after = placed(before, facades)
        if after != before:
            out[entity_id] = after
    return out


def given_facades(facades: list, openings: dict, windows) -> list | None:
    """The sheet's window sides with what Confort knows and the sheet does not: an exact angle for a side the sheet has
    without one, or the windows' sides when the sheet has none. Never a side's angle the sheet already holds, never a
    side added to a list the person gave. None when nothing is new."""
    merged = [dict(f) for f in facades]
    new = False
    for entity_id in windows or ():
        meta = (openings or {}).get(entity_id) or {}
        side, azimuth = window_side(meta), meta.get("azimuth")
        # An angle that does not round to the window's side would land on another side of the sheet.
        exact = azimuth if side is not None and side_of(azimuth) == side else None
        if side is None:
            continue
        found = next((f for f in merged if f["side"] == side), None)
        if found is None and not facades:
            merged.append({"side": side, **({"azimuth": exact} if exact is not None else {})})
            new = True
        elif found is not None and found.get("azimuth") is None and exact is not None:
            found["azimuth"] = exact
            new = True
    return merged if new else None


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


async def async_follow(hass, foyer, configuration=None):
    """Once per start: hand over, then listen to the sheet."""
    if hass.data.get(FOLLOWING):
        return
    hass.data[FOLLOWING] = True
    try:
        house = {"vitrage": foyer.get("vitrage"), "murs": WALLS.get(foyer.get("murs")),
                 "occupation": "vide_journee" if foyer.get("journee_vide") else None}
        rooms = {config["area_id"]: room_values(config) for _, config in linked_rooms(hass)}
        await socle.async_seed_home(hass, DOMAIN, house=house, rooms=rooms)
        if configuration is not None and not configuration.home.get(GIVEN):
            await async_hand_over(hass)
            configuration.home = {**configuration.home, GIVEN: True}
            await configuration.store.async_save(configuration.home)
        if configuration is not None and not configuration.home.get(SPACES_MENDED):
            await async_mend_spaces(hass)
            configuration.home = {**configuration.home, SPACES_MENDED: True}
            await configuration.store.async_save(configuration.home)
        if configuration is not None and not configuration.home.get(SIDES_GIVEN):
            await async_hand_over_sides(hass)
            configuration.home = {**configuration.home, SIDES_GIVEN: True}
            await configuration.store.async_save(configuration.home)
        await async_take(hass, configuration)
    except Exception:  # noqa: BLE001 - the sheet never keeps a room from starting
        _LOGGER.warning("Fiche « Ma maison » non reprise", exc_info=True)

    async def heard():
        await async_take(hass, configuration)

    async_dispatcher_connect(hass, socle.SIGNAL_HOME, heard)


async def async_hand_over(hass):
    """Once: Confort's « Même air » links between two rooms the sheet knows, where the sheet links neither, and its
    rooms marked not heated. The sheet then leads; a value it already holds is never changed."""
    home = await socle.async_home(hass)
    sheet = {room["area_id"]: room for room in home["rooms"] if room.get("area_id")}
    by_entry = {entry.entry_id: config for entry, config in linked_rooms(hass)}
    alone = {area for area, room in sheet.items()
             if not room.get("open_to") and not any(o.get("open_to") == room["id"] for o in home["rooms"])}
    for config in by_entry.values():
        area = config["area_id"]
        for other in config.get("open_to") or ():
            target = (by_entry.get(other) or {}).get("area_id")
            # The first link given decides; a room then joined is no longer alone.
            if area in alone and target in alone and target != area:
                await socle.async_set_room(hass, area, {"open_to": target}, source=DOMAIN)
                alone -= {area, target}
    # On the sheet, a room open onto another takes that one's heating: a kitchen without a radiator, open onto a heated
    # living room, is in a heated space, whichever of the two opens onto the other.
    home = await socle.async_home(hass)
    warm = {space_of(home, config["area_id"]) for config in by_entry.values() if config.get("heated", True) is not False}
    for config in by_entry.values():
        area = config["area_id"]
        if config.get("heated") is False and sheet.get(area, {}).get("heated", False) is True and space_of(home, area) not in warm:
            await socle.async_set_room(hass, area, {"heated": False}, source=DOMAIN)


def space_of(home, area_id):
    """The sheet's space an area is in, or None."""
    return next((r.get("space") or r["id"] for r in home["rooms"] if r.get("area_id") == area_id), None)


async def async_mend_spaces(hass):
    """Once: before 4.0, a kitchen marked not heated gave that to the whole space it is the first room of. The living room
    lost its level (the lab, 27 December). A space of several rooms, one of which has its thermostat in Confort, is heated."""
    home = await socle.async_home(hass)
    warm = {space_of(home, config["area_id"]) for _, config in linked_rooms(hass) if (config.get("sources") or {}).get("heating")}
    for space in home.get("spaces") or ():
        if len(space["rooms"]) > 1 and not space["heated"] and space["id"] in warm:
            await socle.async_set_room(hass, space["id"], {"heated": True}, source=DOMAIN)


async def async_hand_over_sides(hass):
    """Once: the exact window angles Confort held, for the sides the sheet knows without one (`given_facades`)."""
    home = await socle.async_home(hass)
    sheet = {room["area_id"]: room for room in home["rooms"] if room.get("area_id")}
    for _, config in linked_rooms(hass):
        room = sheet.get(config["area_id"])
        if room is None:
            continue
        merged = given_facades(facades_of(room), config.get("openings"), config.get("windows"))
        if merged is not None:
            await socle.async_set_room(hass, config["area_id"], {"facades": merged}, source=DOMAIN)
            room["facades"] = merged


async def async_take(hass, configuration=None):
    """The sheet's surface, height and heating into each linked room that differs (its update listener reloads it), and
    its spaces: a room whose shared air changes with them is reloaded."""
    try:
        home = await socle.async_home(hass)
    except Exception:  # noqa: BLE001
        _LOGGER.warning("Fiche « Ma maison » illisible", exc_info=True)
        return
    hass.data[SHEET_HOUSE] = from_sheet(home.get("house") or {})
    before = _volumes(hass, configuration)
    hass.data[SHEET_ROOMS], hass.data[SHEET_SPACES] = read_rooms(home)
    sheet = {room["area_id"]: room for room in home["rooms"] if room.get("area_id")}
    updated = set()
    for entry, config in list(linked_rooms(hass)):
        room = sheet.get(config["area_id"])
        if not room:
            continue
        built = dict(config.get("room") or {})
        # A room open onto another is counted with it: its surface is said once, on the room it opens onto.
        wanted = built if room.get("open_to") else {**built, **{key: room[key] for key, (low, high) in ROOM_NUMBERS.items()
                                                               if isinstance(room.get(key), (int, float)) and low <= room[key] <= high}}
        heated = room.get("heated", True) is not False
        openings = config.get("openings") or {}
        placed_openings = place_openings(openings, config.get("windows"), facades_of(room))
        if wanted != built or heated != (config.get("heated", True) is not False) or placed_openings != openings:
            hass.config_entries.async_update_entry(entry, options={**entry.options, "room": wanted, "heated": heated,
                                                                   **({"openings": placed_openings} if placed_openings != openings else {})})
            updated.add(entry.entry_id)
    after = _volumes(hass, configuration)
    for entry_id in sorted(k for k in after if before.get(k) != after[k] and k not in updated):
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry is not None and entry.state.value == "loaded":
            hass.async_create_task(hass.config_entries.async_reload(entry_id))


def _volumes(hass, configuration):
    """Each room's shared air, as Confort reads it now."""
    if configuration is None or not hasattr(configuration, "volume"):
        return {}
    return {entry.entry_id: tuple(configuration.volume(entry.entry_id)) for entry in configuration.entries()}


async def async_give(hass, area_id, config):
    """A room saved in Confort: its size goes to the sheet, which stays the one figure, and the exact angles of its
    windows for the sides the sheet knows without one (`given_facades`)."""
    values = room_values(config)
    if not area_id:
        return
    try:
        if config.get("windows"):
            home = await socle.async_home(hass)
            room = next((r for r in home["rooms"] if r.get("area_id") == area_id), None)
            merged = given_facades(facades_of(room), config.get("openings"), config["windows"]) if room else None
            if merged is not None:
                values = {**values, "facades": merged}
        if not values:
            return
        await socle.async_set_room(hass, area_id, values, source=DOMAIN)
    except Exception:  # noqa: BLE001 - saving the room never fails for the sheet
        _LOGGER.warning("Fiche « Ma maison » non mise à jour pour %s", area_id, exc_info=True)

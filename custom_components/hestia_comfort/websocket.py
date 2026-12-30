"""What the cards and the panel ask: the rooms' views (v2), the home's, « C'est voulu », and the settings."""
from collections import OrderedDict
import functools
import time

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.components.websocket_api.messages import construct_event_message
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import callback
from homeassistant.helpers.event import async_call_later
from homeassistant.helpers import area_registry as ar, floor_registry as fr
from homeassistant.helpers.json import json_bytes
from homeassistant.util import dt as dt_util

from .configuration import get_configuration
from .const import DOMAIN, VIEW_VERSION
from .engine.house import SUBJECTS
from .engine.i18n import speaking
from .home import async_home
from .floors import room_floor


# The panel's language, sent with each of its commands: its errors and words come back in it (engine/i18n.py).
LANGUAGE = vol.Optional("language")


def spoken(handler):
    """A panel command answered in the panel's language."""
    @functools.wraps(handler)
    async def answer(hass, connection, msg):
        with speaking(msg.get("language")):
            await handler(hass, connection, msg)
    return answer


@callback
def async_setup_websocket(hass):
    websocket_api.async_register_command(hass, ws_view)
    websocket_api.async_register_command(hass, ws_entries)
    websocket_api.async_register_command(hass, ws_subscribe)
    websocket_api.async_register_command(hass, ws_home_subscribe)
    websocket_api.async_register_command(hass, ws_review)
    websocket_api.async_register_command(hass, ws_respond)
    for command in (ws_configuration, ws_discover, ws_overview, ws_weather, ws_validate, ws_save, ws_remove):
        websocket_api.async_register_command(hass, command)


# A view that did not change is sent again only this often: the cards call a view older than 75 s stale.
HEARTBEAT_SECONDS = 30
# The home card's rooms refreshing together (a shared air, a sensor seen by several) are sent in one message.
HOME_GROUPING_SECONDS = 1.0


def _stable(value):
    """The message without its computing times, to tell a refresh that changed nothing."""
    if isinstance(value, dict):
        return {k: _stable(v) for k, v in value.items() if k != "computed_at"}
    if isinstance(value, list):
        return [_stable(v) for v in value]
    return value


# The last room views turned into text, shared by every card subscribed to them (PLAN-OPTIMISATION.md, point 4): a view
# is converted once per update, not once per card. {id(view): (view, stable text, text)}: the view is kept, so that its
# id is not given to another one while it is here.
_TEXTS = OrderedDict()
TEXTS_KEPT = 32


def _texts(view):
    """The view as text without its computing times (to tell a refresh that changed nothing), and as sent."""
    found = _TEXTS.get(id(view))
    if found is not None and found[0] is view:
        return found[1], found[2]
    stable, text = json_bytes(_stable(view)), json_bytes(view)
    _TEXTS[id(view)] = (view, stable, text)
    _TEXTS.move_to_end(id(view))
    while len(_TEXTS) > TEXTS_KEPT:
        _TEXTS.popitem(last=False)
    return stable, text


class _Sender:
    """Sends a subscription's message when it changed, or as a heartbeat when it did not for HEARTBEAT_SECONDS."""

    def __init__(self, connection, msg_id):
        self.connection, self.msg_id = connection, msg_id
        self.last, self.sent_at = None, 0.0

    def __call__(self, payload, force=False):
        if set(payload) == {"version", "view"} and isinstance(payload["view"], dict):
            stable, text = _texts(payload["view"])
            body = b'{"version":%d,"view":%s}' % (payload["version"], text)
        else:
            stable, body = json_bytes(_stable(payload)), json_bytes(payload)
        now = time.monotonic()
        if not force and stable == self.last and now - self.sent_at < HEARTBEAT_SECONDS:
            return
        self.last, self.sent_at = stable, now
        self.connection.send_message(construct_event_message(self.msg_id, body))


def loaded_entries(hass):
    # Home Assistant drops runtime_data while a room unloads (a reload, a removal): such a room is not served yet.
    return sorted((e for e in hass.config_entries.async_entries(DOMAIN)
                   if e.state is ConfigEntryState.LOADED and not e.data.get("home")
                   and getattr(e, "runtime_data", None) is not None), key=lambda e: e.title)


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/entries"})
@callback
def ws_entries(hass, connection, msg):
    def volume(entry):
        coordinator = getattr(entry, "runtime_data", None)
        partners = getattr(coordinator, "partners", None) or []
        return [p["entry_id"] for p in partners], getattr(coordinator, "volume_name", None) if partners else None
    # Rooms sharing one air carry their volume, so that a card editor offers them as one choice.
    connection.send_result(msg["id"], [{"entry_id": e.entry_id, "title": e.title, "area_id": {**e.data, **e.options}.get("area_id"),
        "volume": volume(e)[0], "volume_name": volume(e)[1]} for e in loaded_entries(hass)])


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/subscribe", vol.Optional("entry_id"): str})
@callback
def ws_subscribe(hass, connection, msg):
    entries = loaded_entries(hass)
    wanted = msg.get("entry_id")
    entry = next((e for e in entries if e.entry_id == wanted), None) if wanted else entries[0] if len(entries) == 1 else None
    if entry is None:
        code = "not_found" if wanted else "choose_entry" if entries else "not_configured"
        connection.send_error(msg["id"], code, "Choisissez une pièce Hestia Comfort chargée")
        return
    coordinator = entry.runtime_data
    sender = _Sender(connection, msg["id"])

    @callback
    def send():
        if not coordinator.last_update_success or coordinator.data is None:
            sender({"version": VIEW_VERSION, "unavailable": True})
            return
        sender({"version": VIEW_VERSION, "view": coordinator.data})

    @callback
    def stopped():
        connection.send_message(websocket_api.event_message(msg["id"], {"version": VIEW_VERSION, "reload": True}))

    remove_view = coordinator.async_add_listener(send)
    coordinator.stop_listeners.add(stopped)
    removed = False

    @callback
    def unsubscribe():
        nonlocal removed
        if removed:
            return
        removed = True
        remove_view()
        coordinator.stop_listeners.discard(stopped)

    connection.subscriptions[msg["id"]] = unsubscribe
    connection.send_result(msg["id"])
    send()


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/home_subscribe", vol.Optional("changes", default=False): bool})
@callback
def ws_home_subscribe(hass, connection, msg):
    """The home card: every room view plus the synthesis, refreshed when any room changes.

    With `changes` (PLAN-OPTIMISATION.md, point 12): every room once, then only the rooms that changed, with the rooms'
    order and the synthesis — 93 ko each time a single room moved before. A card older than this asks without it and
    gets every room each time; a Hestia Comfort older than this refuses `changes`, and the card asks again without it."""
    entries = loaded_entries(hass)
    if not entries:
        connection.send_error(msg["id"], "not_configured", "Aucune pièce Hestia Comfort chargée")
        return
    coordinators = [e.runtime_data for e in entries]
    by_entry = {e.entry_id: c for e, c in zip(entries, coordinators)}
    sender = _Sender(connection, msg["id"])
    pending = None
    # What each room and the synthesis were when last sent, and when (`changes` only).
    sent = {"rooms": {}, "home": None, "at": 0.0}

    @callback
    def soon():
        nonlocal pending
        if pending is None:
            pending = async_call_later(hass, HOME_GROUPING_SECONDS, send)

    @callback
    def send(_now=None):
        nonlocal pending
        pending = None
        views, keys, alive = [], {}, []
        for entry in entries:
            # The coordinator seen at subscription: the room may be reloading, and Home Assistant has then dropped runtime_data.
            c = getattr(entry, "runtime_data", None) or by_entry[entry.entry_id]
            live = c.last_update_success and c.data
            if live:
                alive.append(c)
            view = c.data if live else {
                "version": VIEW_VERSION, "entry_id": entry.entry_id, "title": entry.title, "unavailable": True,
                "area_id": {**entry.data, **entry.options}.get("area_id"), "computed_at": dt_util.utcnow().isoformat()}
            floor = room_floor(hass, {**entry.data, **entry.options})
            views.append({**view, "floor": floor})
            if msg.get("changes"):
                # The room's view as already turned into text for its cards (_texts), and its floor.
                keys[entry.entry_id] = ((_texts(view)[0] if live else json_bytes(_stable(view))), json_bytes(floor))
        home = alive[0].home.synthesis(alive) if alive else None
        if not msg.get("changes"):
            sender({"version": VIEW_VERSION, "rooms": views, "home": home})
            return
        changed = [v for v in views if keys[v["entry_id"]] != sent["rooms"].get(v["entry_id"])]
        home_key, now = json_bytes(_stable(home)), time.monotonic()
        if not changed and home_key == sent["home"] and now - sent["at"] < HEARTBEAT_SECONDS:
            return
        sent.update(rooms=keys, home=home_key, at=now)
        connection.send_message(construct_event_message(msg["id"], json_bytes(
            {"version": VIEW_VERSION, "changed": changed, "order": [v["entry_id"] for v in views], "home": home})))

    @callback
    def stopped():
        connection.send_message(websocket_api.event_message(msg["id"], {"version": VIEW_VERSION, "reload": True}))

    removers = [c.async_add_listener(soon) for c in coordinators]
    removers.extend(hass.bus.async_listen(event, callback(lambda _: soon())) for event in
                    (ar.EVENT_AREA_REGISTRY_UPDATED, fr.EVENT_FLOOR_REGISTRY_UPDATED))
    for c in coordinators:
        c.stop_listeners.add(stopped)

    @callback
    def unsubscribe():
        nonlocal pending
        if pending is not None:
            pending()
            pending = None
        for remove in removers:
            remove()
        removers.clear()
        for c in coordinators:
            c.stop_listeners.discard(stopped)

    connection.subscriptions[msg["id"]] = unsubscribe
    connection.send_result(msg["id"])
    send()


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/view", vol.Required("entry_id"): str})
@callback
def ws_view(hass, connection, msg):
    entry = hass.config_entries.async_get_entry(msg["entry_id"])
    coordinator = getattr(entry, "runtime_data", None) if entry is not None else None
    if entry is None or entry.domain != DOMAIN or entry.state is not ConfigEntryState.LOADED or coordinator is None:
        connection.send_error(msg["id"], "not_found", "Pièce Hestia Comfort non chargée")
        return
    connection.send_result(msg["id"], coordinator.data)


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/review"})
@websocket_api.async_response
async def ws_review(hass, connection, msg):
    """The comfort review of the home over the past year (review_source.py)."""
    from .review_source import async_review
    try:
        result = await async_review(hass)
    except Exception as err:  # the recorder may be missing or busy: the page says so instead of hanging
        connection.send_error(msg["id"], "not_available", str(err))
    else:
        connection.send_result(msg["id"], result)


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/respond", vol.Required("entry_id"): str, vol.Required("subject"): vol.In(SUBJECTS)})
@websocket_api.async_response
async def ws_respond(hass, connection, msg):
    """« C'est voulu », pressed on a card: Confort says nothing more about it today (engine/house.py `want`)."""
    coordinator = next((e.runtime_data for e in loaded_entries(hass) if e.entry_id == msg["entry_id"]), None)
    if coordinator is None:
        connection.send_error(msg["id"], "not_found", "Pièce Hestia Confort non chargée")
        return
    until = await (await async_home(hass)).respond(coordinator, msg["subject"])
    connection.send_result(msg["id"], {"until": until.isoformat()})


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/configuration", LANGUAGE: str})
@websocket_api.require_admin
@websocket_api.async_response
@spoken
async def ws_configuration(hass, connection, msg):
    service = await get_configuration(hass)
    connection.send_result(msg["id"], service.snapshot())


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/discover", LANGUAGE: str, vol.Optional("area_id"): str, vol.Optional("entry_id"): str})
@websocket_api.require_admin
@websocket_api.async_response
@spoken
async def ws_discover(hass, connection, msg):
    service = await get_configuration(hass)
    try:
        result = service.discover(msg.get("area_id"), msg.get("entry_id"))
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_config", str(err))
    else:
        connection.send_result(msg["id"], result)


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/overview", LANGUAGE: str})
@websocket_api.require_admin
@websocket_api.async_response
@spoken
async def ws_overview(hass, connection, msg):
    service = await get_configuration(hass)
    connection.send_result(msg["id"], service.overview())


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/weather_proposal", LANGUAGE: str, vol.Optional("entry_id"): str})
@websocket_api.require_admin
@websocket_api.async_response
@spoken
async def ws_weather(hass, connection, msg):
    service = await get_configuration(hass)
    try:
        connection.send_result(msg["id"], service.weather_proposal(msg.get("entry_id")))
    except ValueError as err:
        connection.send_error(msg["id"], "not_available", str(err))


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/validate_config", LANGUAGE: str, vol.Required("config"): dict, vol.Optional("home", default=False): bool})
@websocket_api.require_admin
@websocket_api.async_response
@spoken
async def ws_validate(hass, connection, msg):
    service = await get_configuration(hass)
    try:
        config, warnings = service.validate(msg["config"], home=msg["home"])
    except (ValueError, TypeError) as err:
        connection.send_error(msg["id"], "invalid_config", str(err))
    else:
        connection.send_result(msg["id"], {"config": config, "warnings": warnings, "revision": service.revision()})


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/save_config", LANGUAGE: str, vol.Required("config"): dict,
    vol.Required("revision"): str, vol.Optional("entry_id"): str, vol.Optional("home", default=False): bool,
    vol.Optional("acknowledged", default=[]): [str]})
@websocket_api.require_admin
@websocket_api.async_response
@spoken
async def ws_save(hass, connection, msg):
    service = await get_configuration(hass)
    try:
        result = await service.save(msg["config"], msg["revision"], msg.get("entry_id"), home=msg["home"], acknowledged=msg["acknowledged"])
    except (ValueError, TypeError) as err:
        connection.send_error(msg["id"], "invalid_config", str(err))
    else:
        connection.send_result(msg["id"], result)


@websocket_api.websocket_command({vol.Required("type"): "hestia_comfort/remove_room", LANGUAGE: str, vol.Required("entry_id"): str, vol.Required("revision"): str})
@websocket_api.require_admin
@websocket_api.async_response
@spoken
async def ws_remove(hass, connection, msg):
    service = await get_configuration(hass)
    try:
        result = await service.remove(msg["entry_id"], msg["revision"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid_config", str(err))
    else:
        connection.send_result(msg["id"], result)

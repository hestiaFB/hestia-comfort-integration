"""« Lumières »: what a coloured light should do for a verdict, decided without Home Assistant (light_driver.py sends it)."""

from .verdict import strongest

# The look of each state when the person kept Hestia-FB's colours (frontend/lights.ts holds the same).
DEFAULT_LOOKS = {"calm": {"colour": "#aad6e5", "effect": "keep", "brightness": 40},
                 "benefit": {"colour": "#a5d6ae", "effect": "solid", "brightness": 50},
                 "action": {"colour": "#f1b277", "effect": "solid", "brightness": 70},
                 "airing": {"colour": "#aad6e5", "effect": "solid", "brightness": 60},
                 "urgent": {"colour": "#e8857f", "effect": "flash", "brightness": 100}}
# Only a gesture or an alert may turn on a light that was off (« L'allumer pour un geste ou une alerte »).
WAKING = ("action", "urgent")
MOODS = {"calm": "calm", "best": "calm", "benefit": "benefit", "action": "action", "urgent": "urgent"}
NIGHT = (22, 7)


def state_key(verdict):
    """The banner's state as the light knows it: an airing going on before its mood; « À vérifier » has no look."""
    if not verdict:
        return None
    if verdict.get("gesture") == "keep_open":
        return "airing"
    return MOODS.get(verdict.get("mood"))


def for_light(verdicts):
    """The verdict a light follows among several (the whole home, or rooms sharing one air): the strongest of those that
    have a look. A room « À vérifier » or « Conseil en attente » (a sensor gone silent) has none: counted, it outranked the
    calm rooms and froze the light on its last gesture (27 November, a bathroom sensor silent for two days)."""
    return strongest([v for v in verdicts if v and state_key(v) is not None])


def is_night(hour):
    start, end = NIGHT
    return hour >= start or hour < end


def blocked(rule, hour, someone_home):
    """The safeguards chosen in the hub: never at night, only when someone is home."""
    return bool((rule.get("night") and is_night(hour)) or (rule.get("presence") and not someone_home))


def rgb(colour):
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def plan(rule, key, *, is_on, hour, someone_home, ours):
    """What to send: ("on", data), ("off", None), ("restore", None) to put back what was there before Hestia-FB, or None.

    `ours` says Hestia-FB changed this light and remembers how it was; a light Hestia-FB never touched is only ever changed
    when it is on, or woken for a gesture or an alert when the person allowed it."""
    if key is None:
        return None
    look = (rule.get("states") or {}).get(key) or DEFAULT_LOOKS[key]
    if look["effect"] == "keep" or blocked(rule, hour, someone_home):
        return ("restore", None) if ours else None
    if not is_on and not ours and not (rule.get("wake") and key in WAKING):
        return None
    if look["effect"] == "off":
        return ("off", None)
    data = {"brightness_pct": look["brightness"]}
    if look.get("colour"):
        data["rgb_color"] = rgb(look["colour"])
    if look["effect"] == "flash":
        data["flash"] = "long"
    elif look["effect"] != "solid":
        data["effect"] = look["effect"]
    return ("on", data)


# A WLED effect's speed (its segment's « Vitesse », 0 to 255), by the hub's three words.
SPEEDS = {"slow": 60, "normal": 128, "fast": 220}


def speed(rule, key):
    """The WLED speed of a state's effect, or None when the look does not move (nothing changed, off, fixed, a flash)."""
    look = (rule.get("states") or {}).get(key) or DEFAULT_LOOKS.get(key) or {}
    if look.get("effect") in (None, "keep", "off", "solid", "flash"):
        return None
    return SPEEDS.get(look.get("speed") or "normal", SPEEDS["normal"])


# LightEntityFeature.FLASH: a light without it ignores « flash ».
FLASH = 8


def _named(effects, name):
    return next((e for e in effects or () if str(e).lower() == name), None)


def fit(data, attributes):
    """The call fitted to what the light can do: a light that cannot flash blinks with its own « Blink » effect, and
    « Fixe » stops an effect already running (a WLED strip keeps its rainbow under a new colour otherwise)."""
    data, effects = dict(data), attributes.get("effect_list") or ()
    if "flash" in data and not int(attributes.get("supported_features") or 0) & FLASH:
        del data["flash"]
        blink = _named(effects, "blink")
        if blink:
            data["effect"] = blink
    if "effect" not in data and "flash" not in data:
        solid = _named(effects, "solid")
        if solid:
            data["effect"] = solid
    return data


def snapshot(state, attributes):
    """How a light was before Hestia-FB changed it, enough to put it back."""
    if state != "on":
        return {"on": False}
    kept = {"on": True}
    if attributes.get("brightness") is not None:
        kept["brightness"] = attributes["brightness"]
    if attributes.get("rgb_color") is not None:
        kept["rgb_color"] = list(attributes["rgb_color"])
    elif attributes.get("color_temp_kelvin") is not None:
        kept["color_temp_kelvin"] = attributes["color_temp_kelvin"]
    if attributes.get("effect") and attributes["effect"] in (attributes.get("effect_list") or ()):
        kept["effect"] = attributes["effect"]
    return kept


# The looks Hestia-FB shows only for its advice: a light wearing one was changed by Hestia-FB, never set so by the person.
ADVICE_LOOKS = ("benefit", "action", "airing", "urgent")


def wears_advice(rule, kept):
    """The light, as remembered, wears one of Hestia-FB's advice colours: it cannot be how the light was before Hestia-FB.
    Kept as « before », it was put back every night at 22 h (23 December, the LED blinking orange all night)."""
    if not kept.get("on") or kept.get("rgb_color") is None:
        return False
    looks = {**DEFAULT_LOOKS, **(rule.get("states") or {})}
    return any(looks[k].get("colour") and looks[k].get("effect") not in ("keep", "off")
               and _same_colour(kept["rgb_color"], rgb(looks[k]["colour"])) for k in ADVICE_LOOKS if k in looks)


def _same_colour(a, b):
    """The same colour, whatever its brightness: some lights give it back scaled to 255 (ESPHome, Hue)."""
    def scaled(c):
        top = max(c) or 1
        return [v * 255 / top for v in c]
    return all(abs(x - y) <= 3 for x, y in zip(scaled(list(a)), scaled(list(b))))


def before(rule, state, attributes):
    """How the light was before Hestia-FB, to put back later; off when it already wears an advice colour of Hestia-FB."""
    kept = snapshot(state, attributes)
    return {"on": False} if wears_advice(rule, kept) else kept


def restore(kept):
    """The service call that puts a light back as `snapshot` saw it."""
    if not kept.get("on"):
        return ("turn_off", {})
    return ("turn_on", {k: v for k, v in kept.items() if k != "on"})

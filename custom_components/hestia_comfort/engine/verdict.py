"""The advice as states for automations and for a coloured light: the same decision as the card, never another one."""

from .house import SUBJECTS

LEVEL_RANK = {"calm": 0, "neutral": 1, "benefit": 2, "action": 3, "urgent": 4}
PILLS = {"calm": "Tout va bien", "benefit": "À saisir", "action": "Geste conseillé", "urgent": "Attention", "neutral": "À vérifier"}
# « Situation »: every state 3.x could give stays an option, so that an automation or a translation never meets a hole.
STATES = ("action", "benefit", "best", "calm", "neutral", "optimized", "sensor_silent", "sensors_silent", "starting", "too_cold", "urgent")
# The card's colours (hestia-charte.css, oklch converted to sRGB): blue all is well, green a benefit, orange a gesture.
COLOURS = {"calm": (170, 214, 229), "benefit": (165, 214, 174), "action": (241, 178, 119), "urgent": (234, 140, 143), "neutral": (177, 177, 177)}
# The same hues, saturated, for a coloured light: a pastel looks white on a LED.
HUES = {"calm": 195, "benefit": 131, "action": 29, "urgent": 358, "neutral": None}
# What asks the person to act now: the LED's « something to do ».
ACTING = ("open", "close", "hood", "purify")
# Why, for the « Raison » diagnostic sensor.
REASONS = ("nothing", *SUBJECTS)


def verdict(view: dict, language: str) -> dict:
    """The unit's advice in the shape the entities and the lights read; its words in Home Assistant's language."""
    advice = view["advice"]
    mood = advice["mood"]
    rgb = COLOURS[mood]
    return {"title": advice["title"][language], "line": advice["line"][language], "gesture": advice["gesture"], "reason": advice["subject"],
            "pill": PILLS[mood], "state": "starting" if mood == "neutral" and view["starting"] else mood, "level": mood, "mood": mood,
            "colour": "#%02x%02x%02x" % rgb, "rgb": list(rgb), "hue": HUES[mood], "humidity": view["humidity"]["label"], "rank": advice["rank"]}


def strongest(verdicts):
    """The verdict that weighs most among several (rooms of one air, the whole home): a gesture before a calm room."""
    return max(verdicts, key=lambda x: (x["gesture"] in ACTING, LEVEL_RANK.get(x["level"], 0), -x.get("rank", 9)), default=None)

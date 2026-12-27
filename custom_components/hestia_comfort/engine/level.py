"""How comfortable a room is now: comfortable, acceptable, uncomfortable, very uncomfortable (0 to 3).

The worst of the temperature and the air, never their mean: a mean hid more than half of the uncomfortable moments of
the simulated homes. The air is the CO₂, plus the fine particles and the VOC when the room measures them. The same
limits in every home: nothing here is learned nor set room by room. A bedroom whose heating is turned down on purpose
keeps the night's cold limits by day (`eased`). The humidity has its own line, not here.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta

LEVELS = ("comfortable", "acceptable", "uncomfortable", "very_uncomfortable")
# Below / above which the temperature leaves each level: awake, and in a bedroom during the hours of sleep.
COLD = {False: (20, 18, 16), True: (17, 15, 13)}
HOT = {False: (26, 28, 30), True: (24, 26, 28)}
CO2 = (1000, 1500, 2000)
PM25 = (15, 35, 75)
# Particles and VOC count once they have lasted: a peak of a few minutes is not a level.
LASTING = timedelta(minutes=20)
# VOC clearly above the room's usual: this many times its median of the last days. Never more than « acceptable »: each
# sensor's index has its own scale.
VOC_USUAL = 1.5
# A level left only once the measure is this far on the good side: the word does not flicker on a limit.
MARGINS = {"temperature": 0.3, "co2": 50, "pm25": 3, "voc": 0.1}
# On equal levels, the cause said: what a gesture can change first.
ORDER = ("co2", "pm25", "temperature", "voc")


@dataclass
class Memory:
    """What a room's level remembers between two readings."""
    levels: dict = field(default_factory=dict)      # part → its last level
    since: dict = field(default_factory=dict)       # (part, level) → since when the measure is there


def _above(value, limits):
    return sum(value >= limit for limit in limits)


def _held(value_level, held_level, before):
    """The level, coming down only once the measure passed the margin (`held_level`: the level with the margin)."""
    return value_level if before is None or value_level >= before else min(before, held_level)


def temperature_level(value: float, asleep: bool, before: int | None = None, eased: bool = False) -> tuple[int, str | None]:
    """(level, « cold », « hot » or None). `eased`: the night's limits for the cold only."""
    value = round(value, 1)
    def side(margin):
        cold = sum(value < limit + margin for limit in COLD[asleep or eased])
        hot = sum(value > limit - margin for limit in HOT[asleep])
        return max(cold, hot), "cold" if cold > hot else "hot" if hot else None
    level, which = side(0)
    held, held_side = side(MARGINS["temperature"])
    found = _held(level, held, before)
    return found, (which or held_side) if found else None


def co2_level(value: float, before: int | None = None) -> int:
    return _held(_above(value, CO2), _above(value + MARGINS["co2"], CO2), before)


def pm25_level(value: float) -> int:
    return _above(value, PM25)


def _lasting(memory, part, value, limits, margin, now):
    """The highest limit the measure has stayed above for LASTING; its clock stops once it is under it by the margin."""
    found = 0
    for level, limit in enumerate(limits, 1):
        key = (part, level)
        since = memory.since.get(key)
        if value >= limit or (since is not None and now - since >= LASTING and value >= limit - margin):
            memory.since.setdefault(key, now)
            if now - memory.since[key] >= LASTING:
                found = level
        else:
            memory.since.pop(key, None)
    return found


def judge(memory: Memory, now: datetime, *, temperature: float | None = None, co2: float | None = None,
          pm25: float | None = None, voc: float | None = None, voc_usual: float | None = None,
          asleep: bool = False, heated: bool = True, eased: bool = False) -> dict:
    """The room's level now, its cause and each part's own level. A room that is not heated has none; a measure that is
    not there is said (`unmeasured`), never guessed."""
    parts = {}
    if temperature is not None:
        level, side = temperature_level(temperature, asleep, memory.levels.get("temperature"), eased)
        parts["temperature"] = {"level": level, "side": side, "value": temperature}
    if co2 is not None:
        parts["co2"] = {"level": co2_level(co2, memory.levels.get("co2")), "value": co2}
    if pm25 is not None:
        parts["pm25"] = {"level": _lasting(memory, "pm25", pm25, PM25, MARGINS["pm25"], now), "value": pm25}
    if voc is not None and voc_usual:
        parts["voc"] = {"level": _lasting(memory, "voc", voc / voc_usual, (VOC_USUAL,), MARGINS["voc"], now),
                        "value": voc, "usual": voc_usual}
    memory.levels = {k: p["level"] for k, p in parts.items()}
    unmeasured = [k for k, v in (("temperature", temperature), ("air", co2 if co2 is not None else pm25)) if v is None]
    if not heated or not parts:
        return {"level": None, "word": None, "cause": None, "parts": parts, "unmeasured": unmeasured,
                "why": "unheated" if not heated else "silent"}
    worst = max(p["level"] for p in parts.values())
    cause = next((k for k in ORDER if k in parts and parts[k]["level"] == worst), None) if worst else None
    if cause == "temperature":
        cause = parts["temperature"]["side"]
    return {"level": worst, "word": LEVELS[worst], "cause": cause, "parts": parts, "unmeasured": unmeasured, "why": None}


# The points of each level, for a night's, a week's or a month's note: their mean over the time, then a letter.
POINTS = (100, 70, 40, 10)
LETTERS = ((85, "A"), (70, "B"), (55, "C"), (40, "D"))


def score(levels) -> float | None:
    """The mean of the levels' points (an iterable of 0 to 3), or None without any."""
    found = [POINTS[level] for level in levels]
    return sum(found) / len(found) if found else None


def letter(value: float | None) -> str | None:
    return None if value is None else next((name for limit, name in LETTERS if value >= limit), "E")

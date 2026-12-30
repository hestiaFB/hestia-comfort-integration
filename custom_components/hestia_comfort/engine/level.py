"""How comfortable a room is now: comfortable, acceptable, uncomfortable, very uncomfortable (0 to 3).

The worst of the temperature and the air, never their mean: a mean hid more than half of the uncomfortable moments of
the simulated homes. The air is the CO₂, plus the fine particles and the VOC when the room measures them. The same
limits in every home: nothing here is learned nor set room by room. The humidity is barely felt: « acceptable » at worst, and
only once it has lasted (engine/journal.py `lasting`), never for a shower.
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
# A pan that burns does not wait for them: this much smoke for four minutes of the last ten counts at once. Replayed on
# eighteen days of a kitchen (30 December): ten times, against seven for five minutes in a row, which missed three real
# peaks. Three minutes, or 75, speak for a meal being cooked.
HEAVY_SMOKE, HEAVY_LASTS, HEAVY_WITHIN = 100, timedelta(minutes=4), timedelta(minutes=10)
# Smoke, heavy or not, is over once under this.
SMOKE_GONE = 30
# VOC clearly above the room's usual: this many times its median of the last days. Never more than « acceptable »: each
# sensor's index has its own scale.
VOC_USUAL = 1.5
# A level left only once the measure is this far on the good side: the word does not flicker on a limit.
MARGINS = {"temperature": 0.3, "co2": 50, "pm25": 3, "voc": 0.1, "humidity": 3}
# How long a level is held without its measure: a sensor silent for a moment or a restart does not lose the margin, and
# the word does not change while the measure stays where it was (28 December: a living room at 20 °C, at each restart).
HELD = timedelta(hours=1)
# The humidity (%) from which a room is too dry or too humid, once it has lasted two hours.
HUMIDITY, HUMIDITY_LASTING = (30, 70), timedelta(hours=2)
# On equal levels, the cause said: what a gesture can change first.
ORDER = ("co2", "pm25", "temperature", "voc", "humidity")


@dataclass
class HeavySmoke:
    """How much of the last ten minutes was spent in heavy smoke. Each measure holds until the next one, so it is given at
    the hour it came: seen at the next calculation only, up to half a minute was lost at each end."""
    spans: list = field(default_factory=list)       # [from, to], the last one still growing while `on`
    on: bool = False
    since: datetime | None = None                   # the heavy smoke going on, until it is gone

    def add(self, pm25: float | None, now: datetime):
        if self.on:
            self.spans[-1][1] = now
        on = pm25 is not None and pm25 >= HEAVY_SMOKE
        if on and not self.on:
            self.spans.append([now, now])
        self.on = on
        self.spans = [s for s in self.spans if s[1] > now - HEAVY_WITHIN]
        spent = sum((end - max(start, now - HEAVY_WITHIN) for start, end in self.spans), timedelta(0))
        if spent >= HEAVY_LASTS:
            self.since = self.since or self.spans[0][0]
        if self.since and (pm25 is None or pm25 < SMOKE_GONE):
            # Over: the minutes already told do not start another one.
            self.spans, self.since = [], None


@dataclass
class Memory:
    """What a room's level remembers between two readings."""
    levels: dict = field(default_factory=dict)      # part → (its last level, when)
    since: dict = field(default_factory=dict)       # (part, level) → since when the measure is there
    heavy: HeavySmoke = field(default_factory=HeavySmoke)

    def before(self, part: str, now: datetime) -> int | None:
        level, at = self.levels.get(part, (None, now))
        return level if now - at <= HELD else None

    def dump(self) -> dict:
        """What a restart keeps: the levels, and since when the particles and the VOC are high."""
        return {**{part: [level, at.isoformat()] for part, (level, at) in self.levels.items()},
                "since": [[part, level, at.isoformat()] for (part, level), at in self.since.items()]}

    def load(self, saved: dict | None):
        saved = dict(saved or {})
        since = saved.pop("since", [])
        self.levels = {part: (level, datetime.fromisoformat(at)) for part, (level, at) in saved.items()}
        # Saved with their measure: `judge` drops the clocks of a measure that was silent for too long.
        self.since = {(part, level): datetime.fromisoformat(at) for part, level, at in since}


def _above(value, limits):
    return sum(value >= limit for limit in limits)


def _held(value_level, held_level, before):
    """The level, coming down only once the measure passed the margin (`held_level`: the level with the margin)."""
    return value_level if before is None or value_level >= before else min(before, held_level)


def temperature_level(value: float, asleep: bool, before: int | None = None) -> tuple[int, str | None]:
    """(level, « cold », « hot » or None)."""
    value = round(value, 1)
    def side(margin):
        cold = sum(value < limit + margin for limit in COLD[asleep])
        hot = sum(value > limit - margin for limit in HOT[asleep])
        return max(cold, hot), "cold" if cold > hot else "hot" if hot else None
    level, which = side(0)
    held, held_side = side(MARGINS["temperature"])
    found = _held(level, held, before)
    return found, (which or held_side) if found else None


def co2_level(value: float, before: int | None = None) -> int:
    return _held(_above(value, CO2), _above(value + MARGINS["co2"], CO2), before)


def humidity_side(value: float, before: str | None = None) -> str | None:
    """« dry », « humid » or None; `before`: the side held until the margin is passed."""
    low, high = HUMIDITY
    margin = MARGINS["humidity"]
    if value > high or (before == "humid" and value > high - margin):
        return "humid"
    return "dry" if value < low or (before == "dry" and value < low + margin) else None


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


def _heavy(memory, pm25, now):
    """Heavy smoke: each limit counts as lasted, then falls with its own margin."""
    memory.heavy.add(pm25, now)
    if memory.heavy.since:
        for level in range(1, len(PM25) + 1):
            memory.since[("pm25", level)] = min(now - LASTING, memory.since.get(("pm25", level), now))


def _forget(memory, now):
    """The clocks of a measure silent for longer than they last start again: nobody knows what it did meanwhile."""
    gone = {part for part in ("pm25", "voc") if part in memory.levels and now - memory.levels[part][1] > LASTING}
    memory.since = {k: at for k, at in memory.since.items() if k[0] not in gone}


def resume(memory: Memory, journal, now: datetime, local: datetime, voc_usual: float | None):
    """After a restart: since when the particles and the VOC are high, from the journal, so that their twenty minutes do
    not start again."""
    limits = {"pm25": PM25, "voc": (VOC_USUAL * voc_usual,) if voc_usual else ()}
    for part, known in limits.items():
        for level, limit in enumerate(known, 1):
            if slots := journal.above(local, part, limit):
                since = now - timedelta(minutes=10 * slots + local.minute % 10)
                memory.since[(part, level)] = min(since, memory.since.get((part, level), since))


def judge(memory: Memory, now: datetime, *, temperature: float | None = None, co2: float | None = None,
          pm25: float | None = None, voc: float | None = None, voc_usual: float | None = None,
          asleep: bool = False, heated: bool = True, humidity: float | None = None, humidity_lasts: str | None = None) -> dict:
    """The room's level now, its cause and each part's own level. A room that is not heated has none; a measure that is
    not there is said (`unmeasured`), never guessed. `humidity_lasts`: the side it has been on for two hours."""
    parts = {}
    _forget(memory, now)
    _heavy(memory, pm25, now)
    if temperature is not None:
        level, side = temperature_level(temperature, asleep, memory.before("temperature", now))
        parts["temperature"] = {"level": level, "side": side, "value": temperature}
    if co2 is not None:
        parts["co2"] = {"level": co2_level(co2, memory.before("co2", now)), "value": co2}
    if pm25 is not None:
        parts["pm25"] = {"level": _lasting(memory, "pm25", pm25, PM25, MARGINS["pm25"], now), "value": pm25}
    if voc is not None and voc_usual:
        parts["voc"] = {"level": _lasting(memory, "voc", voc / voc_usual, (VOC_USUAL,), MARGINS["voc"], now),
                        "value": voc, "usual": voc_usual}
    if humidity is not None:
        side = humidity_lasts if humidity_lasts and humidity_side(humidity, humidity_lasts) == humidity_lasts else None
        parts["humidity"] = {"level": int(side is not None), "side": side, "value": humidity}
    memory.levels.update({k: (p["level"], now) for k, p in parts.items()})
    unmeasured = [k for k, v in (("temperature", temperature), ("air", co2 if co2 is not None else pm25)) if v is None]
    if not heated or not set(parts) - {"humidity"}:
        return {"level": None, "word": None, "cause": None, "parts": parts, "unmeasured": unmeasured,
                "why": "unheated" if not heated else "silent"}
    worst = max(p["level"] for p in parts.values())
    cause = next((k for k in ORDER if k in parts and parts[k]["level"] == worst), None) if worst else None
    if cause in ("temperature", "humidity"):
        cause = parts[cause]["side"]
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

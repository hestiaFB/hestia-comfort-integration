"""What each room lived through, ten minutes at a time: the day's strip, the night's note, the week's.

Each slot keeps the mean of the measures; its level is the same as the card's (engine/level.py), so that « now »,
« last night » and « this week » are one scale. The slots come from the running room, and from Home Assistant's history
for what happened before (a new installation finds its last days at once). Kept: the measures two days, the levels
five weeks, the nights thirty.
"""
from datetime import date, datetime, timedelta
from statistics import median

from . import level as levels
from .household import Sleep

SLOT = 10                       # minutes
PER_DAY = 24 * 60 // SLOT
MEASURES = ("temperature", "co2", "pm25", "voc", "humidity")
DAYS_KEPT, NIGHTS_KEPT, SLOTS_KEPT = 35, 30, 2
# A night is noted when this share of it was measured.
MEASURED = 0.6
# What a night's sentence names: a level of 2 and more this long, else a level of 1 this long.
STRONG, SLIGHT = 0.125, 0.25
# The room's usual VOC: the median of its days, once it has this many.
USUAL_DAYS = 3
# A week's weak point: this many hours of it at least.
WEAK_SLOTS = 3 * 60 // SLOT
# How the slots are judged: one more at each change of the limits, and the days still in Home Assistant's history are
# judged again, so that a strip never mixes two rules (`Journal.judged`).
RULES = 2
UNMEASURED, AWAY = "-", "x"
CAUSES = {"cold": "f", "hot": "c", "co2": "a", "pm25": "p", "voc": "v", "humid": "h", "dry": "s"}
NAMED = {v: k for k, v in CAUSES.items()}
# An air that rises or falls: how far it moved in half an hour (the VOC as a share of the room's usual).
TREND_SLOTS, TRENDS = 30 // SLOT, {"co2": 100, "pm25": 5, "voc": 0.2}
MOMENTS = ((7, "night"), (12, "morning"), (18, "afternoon"), (22, "evening"), (24, "night"))


def index(local: datetime) -> int:
    return (local.hour * 60 + local.minute) // SLOT


class Journal:
    """One room's. `slots`: {day: {index: [temperature, co2, pm25, voc, humidity]}}; `days`: {day: [levels, causes]}, a
    letter per slot; `voc`: {day: median}; `nights`: the last first."""

    def __init__(self, saved: dict | None = None):
        saved = saved or {}
        self.slots = {d: {int(i): v for i, v in s.items()} for d, s in (saved.get("slots") or {}).items()}
        self.days = {d: list(v) for d, v in (saved.get("days") or {}).items()}
        self.voc = dict(saved.get("voc") or {})
        self.nights = list(saved.get("nights") or [])
        self.until = saved.get("until")
        # The side the humidity has been on for two hours (« humid », « dry »), or None.
        self.lasting = saved.get("lasting")
        # The rules its slots were judged with (`RoomNights.rules`), None for a new or older journal.
        self.judged = saved.get("judged")
        # The slot being filled: (day, index, {measure: (weight, sum)}, away).
        self._now = None

    def dump(self) -> dict:
        return {"slots": {d: {str(i): v for i, v in s.items()} for d, s in self.slots.items()}, "days": self.days, "voc": self.voc,
                "nights": self.nights, "until": self.until, "lasting": self.lasting, "judged": self.judged}

    def usual_voc(self, before: str) -> float | None:
        found = [v for d, v in self.voc.items() if d < before]
        return median(found) if len(found) >= USUAL_DAYS else None

    def trend(self, local: datetime, part: str, value: float, usual: float | None = None) -> str | None:
        """« up » or « down » against half an hour ago; None when it holds, or when that slot was not measured."""
        day, slot = local.date().isoformat(), index(local) - TREND_SLOTS
        if slot < 0:
            day, slot = _before(day), slot + PER_DAY
        cell = self.slots.get(day, {}).get(slot)
        before = cell[MEASURES.index(part)] if cell else None
        if before is None:
            return None
        far = TRENDS[part] * (usual or 1)
        return "up" if value - before >= far else "down" if before - value >= far else None

    def trends(self, local: datetime, parts: dict):
        """Says it on each part of the air (engine/level.py `judge`)."""
        for key in TRENDS:
            if key in parts:
                parts[key]["trend"] = self.trend(local, key, parts[key]["value"], parts[key].get("usual"))

    def above(self, local: datetime, part: str, limit: float) -> int:
        """How many slots in a row, up to the last one over, were above the limit: three are enough to know it lasts."""
        day, slot, found = local.date().isoformat(), index(local), 0
        while found < 3:
            day, slot = (day, slot - 1) if slot else (_before(day), PER_DAY - 1)
            cell = self.slots.get(day, {}).get(slot)
            value = cell[MEASURES.index(part)] if cell else None
            if value is None or value < limit:
                break
            found += 1
        return found

    # ---- Filling ----

    def add(self, local: datetime, values: dict, away: bool, room: "RoomNights") -> bool:
        """One reading of the running room; True when a slot was just completed."""
        day, slot, done = local.date().isoformat(), index(local), False
        if self._now is not None and self._now[:2] != (day, slot):
            self._close(room)
            done = True
        if self._now is None:
            self._now = (day, slot, {}, away)
        sums = self._now[2]
        for key, value in values.items():
            if value is not None:
                n, total = sums.get(key, (0, 0.0))
                sums[key] = (n + 1, total + value)
        return done

    def _close(self, room):
        day, slot, sums, away = self._now
        self._now = None
        self.put(day, slot, [round(sums[k][1] / sums[k][0], 2) if k in sums else None for k in MEASURES], room, away)

    def replay(self, slots: dict, room: "RoomNights", again: bool):
        """The slots of the history, {(day, index): measures}; `again`: those already here are judged by the rules of today,
        the ones of an empty house stay so, and the nights they hold are noted anew."""
        nights, first = self.nights, min(slots, default=("9999",))[0]
        if again:
            self.lasting, self.nights = None, [n for n in nights if n["day"] <= first]
        for (day, slot), values in sorted(slots.items()):
            self.put(day, slot, values, room, again and self.days.get(day, [""])[0][slot:slot + 1] == AWAY)
            if slot == 0:
                # A day over: its usual VOC counts for the next ones.
                self.keep_voc(day)
        for day in sorted(self.slots) if again and room.bedroom else ():
            self.note(day, room)
        if again:
            found = {n["day"] for n in self.nights}
            self.nights += [n for n in nights if n["day"] not in found]
            self.judged = room.rules

    def put(self, day: str, slot: int, values: list, room: "RoomNights", away: bool = False):
        """A slot known, from the running room or from the history."""
        self.slots.setdefault(day, {})[slot] = values
        self.lasting = self._lasts(day, slot)
        level, cause = (AWAY, ".") if away else self._judge(day, slot, values, room)
        line = self.days.setdefault(day, [UNMEASURED * PER_DAY, "." * PER_DAY])
        for n, letter in enumerate((level, cause)):
            line[n] = line[n][:slot] + letter + line[n][slot + 1:]
        self.until = max(self.until or "", f"{day} {slot:03d}")

    def _lasts(self, day, slot):
        """The side of the humidity in every slot of the last two hours; once there, held until the margin is passed."""
        value = self.slots[day][slot][4]
        if value is None:
            return None
        if self.lasting and levels.humidity_side(value, self.lasting) == self.lasting:
            return self.lasting
        side = levels.humidity_side(value)
        for _ in range(int(levels.HUMIDITY_LASTING / timedelta(minutes=SLOT)) - 1):
            if side is None:
                return None
            day, slot = (day, slot - 1) if slot else (_before(day), PER_DAY - 1)
            cell = self.slots.get(day, {}).get(slot)
            if cell is None or cell[4] is None or levels.humidity_side(cell[4]) != side:
                return None
        return side

    def _judge(self, day, slot, values, room):
        temperature, co2, pm25, voc, humidity = values
        if not room.heated:
            return UNMEASURED, "."
        # What must last twenty minutes: this slot and the one before.
        before = self.slots[day].get(slot - 1) if slot else self.slots.get(_before(day), {}).get(PER_DAY - 1)
        parts = {}
        if temperature is not None:
            parts["temperature"] = levels.temperature_level(temperature, room.asleep(day, slot))
        if co2 is not None:
            parts["co2"] = (levels.co2_level(co2), "co2")
        if pm25 is not None and before and before[2] is not None:
            parts["pm25"] = (levels.pm25_level(min(pm25, before[2])), "pm25")
        usual = self.usual_voc(day)
        if voc is not None and usual and before and before[3] is not None:
            parts["voc"] = (int(min(voc, before[3]) >= levels.VOC_USUAL * usual), "voc")
        if not parts:
            return UNMEASURED, "."
        if humidity is not None and self.lasting:
            parts["humidity"] = (1, self.lasting)
        worst = max(n for n, _ in parts.values())
        cause = next(parts[k][1] for k in levels.ORDER if k in parts and parts[k][0] == worst)
        return str(worst), CAUSES[cause] if worst else "."

    def keep_voc(self, before: str):
        """The usual VOC of each day over."""
        for day, slots in self.slots.items():
            found = [v[3] for v in slots.values() if v[3] is not None]
            if day < before and day not in self.voc and len(found) >= PER_DAY // 4:
                self.voc[day] = round(median(found), 2)

    def tidy(self, today: date, room: "RoomNights"):
        """The days over: the usual VOC of each, the nights noted, and what is too old forgotten."""
        self.keep_voc(today.isoformat())
        if room.bedroom:
            for day in sorted({*self.slots, today.isoformat()}):
                self.note(day, room)
        kept = lambda kept_days: (today - timedelta(days=kept_days)).isoformat()
        self.slots = {d: v for d, v in self.slots.items() if d >= kept(SLOTS_KEPT)}
        self.days = {d: v for d, v in self.days.items() if d >= kept(DAYS_KEPT)}
        self.voc = {d: v for d, v in self.voc.items() if d >= kept(14)}
        self.nights = sorted((n for n in self.nights if n["day"] >= kept(NIGHTS_KEPT)), key=lambda n: n["day"], reverse=True)

    # ---- The nights ----

    def note(self, day: str, room: "RoomNights") -> dict | None:
        """The night that ends on `day`, noted once it is over and measured enough; never twice."""
        if any(n["day"] == day for n in self.nights):
            return None
        cells = room.cells(day)
        if self.until is None or not cells or self.until < "{} {:03d}".format(*cells[-1]):
            return None
        values = [self.slots.get(d, {}).get(i) for d, i in cells]
        strip = "".join((self.days.get(d) or [UNMEASURED * PER_DAY])[0][i] for d, i in cells)
        causes = "".join((self.days.get(d) or ["", "." * PER_DAY])[1][i] for d, i in cells)
        rated = [int(c) for c in strip if c.isdigit()]
        if len(rated) < MEASURED * len(cells):
            return None
        mean = lambda n: round(sum(found) / len(found), 1) if (found := [v[n] for v in values if v and v[n] is not None]) else None
        score = levels.score(rated)
        cause, share, strong = None, 0.0, False
        for least, lowest in ((STRONG, 2), (SLIGHT, 1)):
            held = [c for c, s in zip(causes, strip) if s.isdigit() and int(s) >= lowest]
            if len(held) >= least * len(rated):
                cause = max(set(held), key=held.count)
                share, strong, cause = held.count(cause) / len(rated), lowest == 2, NAMED[cause]
                break
        temperature = mean(0)
        record = {"day": day, "letter": levels.letter(score), "score": round(score), "cause": cause, "share": round(share, 2), "strong": strong,
                  "temperature": temperature, "co2": mean(1), "humidity": mean(4), "strip": strip,
                  "temperature_level": levels.temperature_level(temperature, True)[0] if temperature is not None else None,
                  "unmeasured": [k for k, v in (("temperature", temperature), ("air", mean(1) if mean(1) is not None else mean(2))) if v is None],
                  "from": room.sleep.start.strftime("%H:%M"), "to": room.sleep.end_on(date.fromisoformat(day)).strftime("%H:%M")}
        self.nights.append(record)
        return record

    # ---- What the card shows ----

    def today(self, local: datetime) -> dict:
        day = local.date().isoformat()
        line = self.days.get(day) or [UNMEASURED * PER_DAY, "." * PER_DAY]
        found = [v[0] for v in self.slots.get(day, {}).values() if v[0] is not None]
        return {"strip": line[0], "low": round(min(found), 1) if found else None, "high": round(max(found), 1) if found else None}

    def week(self, today: date) -> list[dict]:
        """The last seven days, the oldest first: {"day", "strip"}."""
        days = [(today - timedelta(days=n)).isoformat() for n in range(6, -1, -1)]
        return [{"day": d, "strip": (self.days.get(d) or [UNMEASURED * PER_DAY])[0]} for d in days]

    def lines(self, today: date, days: int = 7):
        """(levels, causes) of the last days."""
        return [self.days[d] for n in range(days) if (d := (today - timedelta(days=n)).isoformat()) in self.days]


class RoomNights:
    """What the journal needs of the room: whether it is heated, a bedroom, and when it sleeps."""

    def __init__(self, sleep: Sleep, bedroom: bool, heated: bool):
        self.sleep, self.bedroom, self.heated = sleep, bedroom, heated
        self.rules = [RULES, heated, bedroom]

    def asleep(self, day: str, slot: int) -> bool:
        return self.bedroom and self.sleep.asleep(datetime.fromisoformat(day) + timedelta(minutes=slot * SLOT))

    def cells(self, day: str) -> list[tuple[str, int]]:
        """The slots of the night that ends on `day`."""
        start, end = self.sleep.night(date.fromisoformat(day))
        out, at = [], start.replace(minute=start.minute // SLOT * SLOT)
        while at < end:
            out.append((at.date().isoformat(), index(at)))
            at += timedelta(minutes=SLOT)
        return out


def _before(day: str) -> str:
    return (date.fromisoformat(day) - timedelta(days=1)).isoformat()


def summary(rooms: list[tuple[str, list]]) -> dict | None:
    """The note of several days, for a room or the home: {"letter", "score", "shares", "weak"}; `rooms`: (name, its
    `lines`), without a name when there is only one. None without anything measured. The weak point: the room, the cause and the time of day that weigh most."""
    counts, weight, hours = [0, 0, 0, 0], {}, {}
    for name, lines in rooms:
        for strip, causes in lines:
            for i, (level, cause) in enumerate(zip(strip, causes)):
                if not level.isdigit():
                    continue
                n = int(level)
                counts[n] += 1
                if n and cause in NAMED:
                    key = (name, NAMED[cause], next(m for h, m in MOMENTS if i * SLOT < h * 60))
                    weight[key] = weight.get(key, 0) + n
                    hours[key] = hours.get(key, 0) + 1
    total = sum(counts)
    if not total:
        return None
    score = sum(p * n for p, n in zip(levels.POINTS, counts)) / total
    key = max((k for k, n in hours.items() if n >= WEAK_SLOTS), key=weight.get, default=None)
    return {"letter": levels.letter(score), "score": round(score), "shares": _percent(counts, total), "hours": round(total * SLOT / 60),
            "weak": {"room": key[0], "cause": key[1], "moment": key[2]} if key else None}


def _percent(counts, total):
    """Whole percentages that add up to 100."""
    exact = [100 * n / total for n in counts]
    out = [int(x) for x in exact]
    for i in sorted(range(4), key=lambda i: exact[i] - out[i], reverse=True)[:100 - sum(out)]:
        out[i] += 1
    return out


def from_history(rows: dict, start: datetime, end: datetime, tz) -> dict:
    """{(day, slot): [values]} from each measure's states: `rows` {measure: [(when, value or None)]}, each state holding
    until the next. Time-weighted mean by slot; a slot must be covered by half at least."""
    out = {}
    for n, key in enumerate(MEASURES):
        points = rows.get(key) or []
        for (at, value), following in zip(points, [*(p[0] for p in points[1:]), end]):
            at = max(at, start)
            if value is None or following <= at:
                continue
            while at < following:
                edge = at + timedelta(seconds=SLOT * 60 - (at.minute % SLOT * 60 + at.second + at.microsecond / 1e6))
                stop = min(edge, following)
                local = at.astimezone(tz)
                cell = out.setdefault((local.date().isoformat(), index(local)), [[0.0, 0.0] for _ in MEASURES])
                seconds = (stop - at).total_seconds()
                cell[n][0] += seconds
                cell[n][1] += seconds * value
                at = stop
    return {k: [round(total / s, 2) if s >= SLOT * 30 else None for s, total in cell] for k, cell in out.items()}

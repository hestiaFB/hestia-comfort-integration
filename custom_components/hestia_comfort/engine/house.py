"""The one advice of the home, and the rare moments when it is worth a notification.

A « unit » is an air: a room, or several rooms open onto each other (« Salon · Cuisine »). Each unit gives one advice,
the first true of this list; the home's is the first true among its units:
1. an open window under the rain, in the gusts, or forgotten in the cold;
2. very loaded air: people in a closed room, or a lot of smoke;
3. an airing going on: « Laissez ouvert », then « Vous pouvez refermer »;
4. « Rien à faire », always with the measure when a limit is passed.
A missing measure takes an advice away, it never makes one. Pure Python: no Home Assistant here (home.py feeds it).
"""
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from .i18n import N_
from .level import HEAVY_SMOKE, HeavySmoke
from .weather import GUSTS, STORM, WIND_KEPT, rained_on
from .words import CAUSES, both, ppm, upper

MINUTE = timedelta(minutes=1)
# Loaded air: said from HIGH once it lasted, gone once clearly under it; an episode is over once the air is good again.
HIGH, HIGH_LASTS, HIGH_GONE, EPISODE_OVER = 1500, 10 * MINUTE, 1400, 1000
# Above this, a reminder: 30 minutes after the first word, then every two hours.
VERY_HIGH, VERY_HIGH_GONE, REMIND_FIRST, REMIND_NEXT = 2000, 1900, 30 * MINUTE, 120 * MINUTE
# Two reminders and no more: who did not act on three words will not on ten, the card goes on saying it. An air that is
# never good again (six people, a blocked extractor) starts a new episode each day, so that the habit below is learned.
REMINDERS, EPISODE_LONGEST = 2, timedelta(hours=24)
# One notification for the air in the whole home at a time: several rooms loaded together say one thing.
HOME_AIR_REST = 180 * MINUTE
# Smoke (PM2.5): on the card from 35, notified from 75, once it lasted.
SMOKE, SMOKE_NOTIFIED, SMOKE_LASTS, SMOKE_GONE = 35, 75, 20 * MINUTE, 30
# Heavy smoke (engine/level.py) is told after five minutes of the last ten only, then held until it is gone.
# The same notification for the same reason waits this long, in one unit.
SAME_REST = 180 * MINUTE
# And a window left open is said twice at most, until it is closed.
SAID_PER_OPENING = 2
# A problem already signalled this many days out of the last fourteen, at the same time of day, is a habit: it stays on
# the card and is notified again only when clearly worse than usual.
HABIT_DAYS, HABIT_WINDOW, HABIT_HOURS, HABIT_WORSE = 3, 14, 1.6, 1.1
# An airing: over under DONE, or once the CO₂ no longer falls (less than STALLED of its excess in ten minutes).
DONE, STALLED, FRESH = 900, 0.06, 430
AIRING_LEAST, AIRING_TRIED = 5 * MINUTE, 15 * MINUTE
# A door opened to go through is not an airing: nothing is said before, unless « Aérez » asked for it.
PASSAGE = 2 * MINUTE
# Without a CO₂ sensor: ten minutes, five when it freezes.
AIRING_BLIND, AIRING_FROST = 10 * MINUTE, 5 * MINUTE
# « Vous pouvez refermer » only makes sense while the outside cools the room.
COOL_OUTSIDE = 15.0
# A window forgotten: this cold outside, open this long, and this much lost by the room.
COLD_OUTSIDE, FORGOTTEN_AFTER, FORGOTTEN_LOSS = 10.0, 20 * MINUTE, 2.0
# While the airing still helps, the cold alone does not make it forgotten before this long.
STILL_AIRING = 45 * MINUTE
# Without a contact, an airing is seen in the CO₂: this share of its excess gone in ten minutes. People leaving a closed
# room make it fall three times slower.
SEEN_FALLING = 0.15
SAID_AFTER_SEEN = 15 * MINUTE
# Aired in strong wind or under the rain because the air asked for it: « Fermez » waits this long, or until the air is good.
SHORT_AIRING = 10 * MINUTE
# What an advice is about, and what « C'est voulu » answers.
SUBJECTS = ("rain", "gust", "forgotten", "air", "smoke", "airing")


@dataclass
class Window:
    id: str
    name: str
    open: bool
    facing: float | None = None
    sheltered: bool = False


@dataclass
class Room:
    id: str
    name: str
    level: dict                          # level.judge
    temperature: float | None = None
    co2: float | None = None
    pm25: float | None = None
    heated: bool = True
    heating: bool | None = None          # its heating runs now; None when nothing says it
    bedroom: bool = False
    kitchen: bool = False
    asleep: bool = False
    purifier: bool | None = None         # on, off, or None without one
    silent: tuple = ()                   # its sensors that stopped answering
    windows: list = field(default_factory=list)


@dataclass
class Unit:
    id: str
    name: str
    rooms: list


@dataclass
class Outside:
    now: datetime                        # with a time zone
    local: datetime
    temperature: float | None = None
    raining: bool = False
    rained_at: datetime | None = None    # the last drop measured
    gust: float | None = None
    wind_from: float | None = None
    polluted: bool = False
    empty: bool = False                  # nobody at home


@dataclass
class Memory:
    """What one unit remembers; `dump` and `Memory.load` keep it through a restart."""
    opened: dict = field(default_factory=dict)      # window → {"at", "temperature", "co2"}
    high_since: datetime | None = None
    air: dict | None = None                         # the episode going on: {"at", "said", "reminded", "times", "max", "usual", "advised", "very"}
    past: list = field(default_factory=list)        # the episodes over: [local ISO, highest]
    smoke: dict = field(default_factory=dict)       # limit → since when
    heavy: HeavySmoke = field(default_factory=HeavySmoke)
    closing: datetime | None = None                 # « Vous pouvez refermer » said since
    seen: datetime | None = None                    # an airing seen in the CO₂, without a contact
    done: datetime | None = None                    # that airing, over since
    wanted: dict = field(default_factory=dict)      # subject → « C'est voulu » until
    notified: dict = field(default_factory=dict)    # subject → last notification
    told: dict = field(default_factory=dict)        # subject → times notified since the windows were opened
    gusts: list = field(default_factory=list)       # the gusts of the last half hour: (when, km/h), the strongest first
    asked: dict | None = None                       # « Aérez » said, and still followed: {"for": air or smoke, "rain": despite the rain}
    trail: deque = field(default_factory=lambda: deque(maxlen=60))   # the CO₂ of the last minutes: (when, value)

    def dump(self) -> dict:
        iso = lambda v: v.isoformat() if v else None
        return {"opened": {k: {**v, "at": iso(v["at"])} for k, v in self.opened.items()},
                "air": {**self.air, "at": iso(self.air["at"]), "said": iso(self.air["said"]), "reminded": iso(self.air["reminded"])} if self.air else None,
                "past": list(self.past), "closing": iso(self.closing), "wanted": {k: iso(v) for k, v in self.wanted.items()},
                "notified": {k: iso(v) for k, v in self.notified.items()}, "told": dict(self.told)}

    @classmethod
    def load(cls, saved: dict | None) -> "Memory":
        saved = saved or {}
        when = lambda v: datetime.fromisoformat(v) if v else None
        air = saved.get("air")
        return cls(opened={k: {**v, "at": when(v["at"])} for k, v in (saved.get("opened") or {}).items()},
                   air={**air, **{k: when(air[k]) for k in ("at", "said", "reminded")}} if air else None,
                   past=[tuple(p) for p in saved.get("past") or []], closing=when(saved.get("closing")),
                   wanted={k: when(v) for k, v in (saved.get("wanted") or {}).items()},
                   notified={k: when(v) for k, v in (saved.get("notified") or {}).items()}, told=dict(saved.get("told") or {}))


@dataclass
class Notice:
    """One notification to send, in every language."""
    unit: str
    room: str
    subject: str
    title: dict
    message: dict


def advice(rank, subject, gesture, mood, title, line, *, room=None, kicker=None, note=None, wanted=False, about=None):
    """`gesture`: what an automation reads; `mood`: the colour (calm, benefit, action, urgent, neutral); `wanted`: offers
    « C'est voulu »; `about`: the measure it speaks of, that the card shows in its ring."""
    return {"rank": rank, "subject": subject, "gesture": gesture, "mood": mood, "title": title, "line": line, "room": room,
            "kicker": kicker or both(N_("Maintenant")), "note": note, "wanted": wanted, "about": about}


# The measure behind an advice; rain and gusts have none. « Rien à faire » has the level's cause.
ABOUT = {"air": "co2", "airing": "co2", "smoke": "pm25", "forgotten": "temperature"}
FELT = {"cold": "temperature", "hot": "temperature", "humid": "humidity", "dry": "humidity"}


def about(key: str | None, room) -> dict | None:
    """One measure of a room, as its level judged it."""
    part = room.level["parts"].get(key)
    return {"key": key, "room": room.id, "asleep": room.asleep, **part} if part else None


class House:
    """The units' memories, and the home's own: one air notification at a time."""

    def __init__(self, memories: dict | None = None, air_said: datetime | None = None):
        self.memories: dict[str, Memory] = memories or {}
        self.air_said = air_said

    def dump(self) -> dict:
        return {"units": {k: m.dump() for k, m in self.memories.items()}, "air_said": self.air_said.isoformat() if self.air_said else None}

    @classmethod
    def load(cls, saved: dict | None) -> "House":
        saved = saved or {}
        return cls({k: Memory.load(v) for k, v in (saved.get("units") or {}).items()},
                   datetime.fromisoformat(saved["air_said"]) if saved.get("air_said") else None)

    def want(self, unit_id: str, subject: str, out: Outside) -> datetime:
        """« C'est voulu »: silent about it for the rest of the day, six hours at least."""
        midnight = out.local.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
        until = out.now + max(midnight - out.local, timedelta(hours=6))
        self.memories.setdefault(unit_id, Memory()).wanted[subject] = until
        return until

    def step(self, unit: Unit, out: Outside) -> tuple[dict, list[Notice]]:
        """The unit's advice now, and the notifications to send."""
        m = self.memories.setdefault(unit.id, Memory())
        m.wanted = {k: until for k, until in m.wanted.items() if until > out.now}
        self._openings(m, unit, out)
        self._wind(m, out)
        said: list[Notice] = []
        found = [a for a in (*self._weather(m, unit, out, said), *self._forgotten(m, unit, out, said), self._air(m, unit, out, said),
                             self._smoke(m, unit, out, said), self._airing(m, unit, out)) if a]
        best = min(found, key=lambda a: a["rank"], default=None) or nothing(unit, out, m)
        if best["subject"] in ABOUT:
            best["about"] = next((about(ABOUT[best["subject"]], r) for r in unit.rooms if r.id == best["room"]), None)
        return best, said

    # ---- What each reason needs ----

    def _notify(self, m, unit, out, said, subject, room, title, message, rest=SAME_REST):
        """A notification, unless the home is empty, it is wanted, or the same one is too recent."""
        last = m.notified.get(subject)
        if out.empty or subject in m.wanted or (last is not None and out.now - last < rest):
            return False
        if subject in ("rain", "gust", "forgotten"):
            if m.told.get(subject, 0) >= SAID_PER_OPENING:
                return False
            m.told[subject] = m.told.get(subject, 0) + 1
        m.notified[subject] = out.now
        said.append(Notice(unit.id, room.id, subject, title, message))
        return True

    @staticmethod
    def _openings(m, unit, out):
        opened = {}
        for room in unit.rooms:
            for w in room.windows:
                if w.open:
                    opened[w.id] = m.opened.get(w.id) or {"at": out.now, "temperature": room.temperature, "co2": _co2(unit)}
        if not opened:
            m.closing = m.asked = None
            m.told = {}
        m.opened = opened
        co2 = _co2(unit)
        if co2 is None:
            m.trail.clear()
        elif not m.trail or out.now - m.trail[-1][0] >= MINUTE:
            m.trail.append((out.now, co2))

    @staticmethod
    def _wind(m, out):
        m.gusts = [g for g in m.gusts if out.now - g[0] <= WIND_KEPT * MINUTE]
        if out.gust is not None:
            # Only what is stronger than all that came after it: the first one since a moment is the strongest since then.
            m.gusts = [*(g for g in m.gusts if g[1] > out.gust), (out.now, out.gust)]

    @staticmethod
    def _sky(m, unit, out, strong, why):
        """What the weather changes to « Aérez »: (a title to wait instead, a note to add). `strong`: worth a little rain."""
        blowing = m.gusts[0][1] if m.gusts else None
        if blowing is not None and blowing >= STORM:
            return both(N_("Attendez que le vent tombe")), both(N_("Rafales jusqu’à {v} km/h."), v=round(blowing))
        notes, wet = [], False
        if out.raining:
            windows = [w for r in unit.rooms for w in r.windows]
            dry = next((w for w in windows if not rained_on(w.sheltered, w.facing, blowing, out.wind_from)), None)
            if dry is None and windows and not strong:
                return both(N_("Attendez que la pluie soit passée")), both(N_("La pluie entrerait par les fenêtres."))
            wet = dry is None
            notes = [both(N_("Il pleut : ouvrez « {name} », la pluie ne l’atteint pas."), name=dry.name) if dry
                     else both(N_("Il pleut : quelques minutes suffisent."))]
        if blowing is not None and blowing >= GUSTS:
            notes.append(both(N_("Vent fort : quelques minutes suffisent.")))
        m.asked = {"for": why, "rain": wet}
        return None, {k: " ".join(n[k] for n in notes) for k in notes[0]} if notes else None

    @staticmethod
    def _borne(m, unit, out, sky):
        """The window was opened because « Aérez » asked for it: no « Fermez » for this sky while the airing is still needed.
        Closed too soon, « Aérez » would only come back."""
        if not m.asked or (sky == "rain" and not (m.asked["rain"] or (m.air and m.air.get("very")))):
            return False
        short = out.now - min(o["at"] for o in m.opened.values()) < SHORT_AIRING
        if m.asked["for"] == "smoke":
            return short and max((r.pm25 for r in unit.rooms if r.pm25 is not None), default=0) >= SMOKE_GONE
        co2 = _co2(unit) or 0
        return co2 >= (DONE if short else HIGH_GONE)

    def _weather(self, m, unit, out, said):
        """The rain first, then the gusts, on the windows open now."""
        opened = [(r, w) for r in unit.rooms for w in r.windows if w.open]
        def reached(w):
            # A window opened once the rain had stopped is not told « il pleut » during the half hour the rain is held.
            since = m.opened[w.id]["at"]
            return (out.raining and rained_on(w.sheltered, w.facing, m.gusts[0][1] if m.gusts else None, out.wind_from)
                    and not (out.rained_at is not None and since > out.rained_at))
        wet = [(r, w) for r, w in opened if reached(w)]
        if wet and "rain" not in m.wanted and not self._borne(m, unit, out, "rain"):
            room, line = wet[0][0], _windows(wet)
            title = both(N_("Fermez, il pleut"))
            if not all(r.asleep for r, _ in wet):
                self._notify(m, unit, out, said, "rain", room, title, line)
            yield advice(1, "rain", "close", "urgent", title, line, room=room.id, wanted=True)
        # The strongest gust since the first window was opened: one opened once the wind had dropped is not told.
        since = min((m.opened[w.id]["at"] for _, w in opened), default=None)
        gust = next((v for at, v in m.gusts if since is not None and at >= since), 0)
        if gust >= GUSTS and "gust" not in m.wanted and (gust >= STORM or not self._borne(m, unit, out, "gust")):
            room, line = opened[0][0], _windows(opened)
            title = both(N_("Fermez, le vent souffle fort"))
            message = {k: line[k] + " " + v for k, v in both(N_("Rafales jusqu’à {v} km/h."), v=round(gust)).items()}
            if gust >= STORM and not all(r.asleep for r, _ in opened):
                self._notify(m, unit, out, said, "gust", room, title, message, rest=2 * SAME_REST)
            yield advice(2, "gust", "close", "urgent" if gust >= STORM else "action", title, message, room=room.id, wanted=True)

    def _forgotten(self, m, unit, out, said):
        """A window forgotten in the cold, in a room that is heated: never a garage (issue 116)."""
        if out.temperature is None or out.temperature >= COLD_OUTSIDE or "forgotten" in m.wanted:
            return
        for room in unit.rooms:
            opened = [w for w in room.windows if w.open]
            if not room.heated or not opened:
                continue
            since = min(m.opened[w.id]["at"] for w in opened)
            before = max((t for w in opened if (t := m.opened[w.id]["temperature"]) is not None), default=None)
            lost = before - room.temperature if before is not None and room.temperature is not None else 0
            lasted = out.now - since
            co2 = _co2(unit)
            helping = co2 is not None and co2 >= EPISODE_OVER and m.closing is None and lasted < STILL_AIRING
            if lasted < FORGOTTEN_AFTER or helping or not (lost >= FORGOTTEN_LOSS or (m.closing and out.now - m.closing >= FORGOTTEN_AFTER)):
                continue
            minutes = both(N_("Ouverte depuis {n} minutes"), n=_round5(lasted)) if len(opened) == 1 else both(N_("Ouvertes depuis {n} minutes"), n=_round5(lasted))
            facts = [both(N_("La pièce a perdu {n} °C."), n=float(round(lost, 1)))] if lost >= 1 else [both(N_("Il fait {t} °C dehors."), t=round(out.temperature))]
            if room.heating:
                facts.append(both(N_("Le chauffage tourne encore.")))
            line = {k: " ".join(f[k] for f in facts) for k in minutes}
            if not room.asleep:
                message = both(N_("{room} : ouverte depuis {n} minutes, {t} °C dehors."), room=room.name, n=_round5(lasted), t=round(out.temperature))
                self._notify(m, unit, out, said, "forgotten", room, both(N_("Fenêtre oubliée ?")), message)
            yield advice(3, "forgotten", "close", "action", both(N_("Fermez la fenêtre")) if len(opened) == 1 else both(N_("Fermez les fenêtres")),
                         line, room=room.id, kicker=minutes, wanted=True)
            return

    def _air(self, m, unit, out, said):
        """People in a closed room. Never in a bedroom asleep: waking someone to say they sleep badly does not help."""
        co2 = _co2(unit)
        if co2 is None:
            m.high_since = m.air = None
            return None
        room = next(r for r in unit.rooms if r.co2 == co2)
        m.high_since = (m.high_since or out.now) if co2 >= (HIGH - 50 if m.high_since else HIGH) else None
        if m.air is None and m.high_since is not None and out.now - m.high_since >= HIGH_LASTS and not room.asleep and not out.empty:
            m.air = {"at": out.now, "said": None, "reminded": None, "times": 0, "max": co2, "usual": _usual(m.past, out.local), "advised": True, "very": False}
        if m.air is None:
            return None
        m.air["max"] = max(m.air["max"], co2)
        if co2 < EPISODE_OVER or out.now - m.air["at"] >= EPISODE_LONGEST:
            started = out.local - (out.now - m.air["at"])
            m.past = [p for p in m.past if out.local.date() - datetime.fromisoformat(p[0]).date() <= timedelta(days=HABIT_WINDOW)]
            m.past.append((started.replace(tzinfo=None).isoformat(timespec="minutes"), round(m.air["max"])))
            m.air = None
            return None
        very = m.air["very"] = co2 >= (VERY_HIGH_GONE if m.air.get("very") else VERY_HIGH)
        m.air["advised"] = co2 >= (HIGH_GONE if m.air["advised"] else HIGH)
        if m.opened or _seen(m, unit, out, co2) or room.asleep or out.empty or "air" in m.wanted or not m.air["advised"]:
            return None
        closed = any(r.windows for r in unit.rooms)
        line = (both(N_("L’air est chargé : {v} ppm de CO₂, tout est fermé."), v=ppm(co2)) if closed
                else both(N_("L’air est chargé : {v} ppm de CO₂."), v=ppm(co2)))
        kicker = upper(both(CAUSES["co2"][2 if very else 1]))
        wait, sky = self._sky(m, unit, out, very, "air")
        if wait:
            # Nothing is notified: « Aérez » will be, once the weather allows it.
            return advice(7, "air", "none", "calm", wait, line, room=room.id, kicker=kicker, note=sky)
        worse = m.air["usual"] is None or co2 > HABIT_WORSE * m.air["usual"]
        if m.air["said"] is None:
            if worse and (self.air_said is None or out.now - self.air_said >= HOME_AIR_REST):
                message = (both(N_("CO₂ à {v} ppm depuis dix minutes, tout est fermé."), v=ppm(co2)) if closed
                           else both(N_("CO₂ à {v} ppm depuis dix minutes."), v=ppm(co2)))
                if sky:
                    message = {k: f"{message[k]} {sky[k]}" for k in message}
                if self._notify(m, unit, out, said, "air", room, both(N_("{room} : aérez"), room=unit.name), message, rest=0 * MINUTE):
                    m.air["said"] = self.air_said = out.now
        elif co2 >= VERY_HIGH and m.air["times"] < REMINDERS:
            last = m.air["reminded"] or m.air["said"]
            if out.now - last >= (REMIND_NEXT if m.air["reminded"] else REMIND_FIRST):
                if self._notify(m, unit, out, said, "air", room, both(N_("{room} : l’air est très chargé"), room=unit.name),
                                both(N_("CO₂ à {v} ppm. Ouvrez, même quelques minutes."), v=ppm(co2)), rest=0 * MINUTE):
                    m.air["reminded"], m.air["times"] = out.now, m.air["times"] + 1
        note = sky or (both(N_("Il gèle dehors : quelques minutes suffisent.")) if out.temperature is not None and out.temperature < 0
                       else both(N_("Confort vous dira quand refermer.")))
        return advice(4 if very else 5, "air", "open", "urgent" if very else "action", both(N_("Aérez")), line, room=room.id,
                      kicker=kicker, note=note, wanted=True)

    def _smoke(self, m, unit, out, said):
        """Fine particles that last: the hood first, the window only when the outside air is not worse."""
        room = max((r for r in unit.rooms if r.pm25 is not None), key=lambda r: r.pm25, default=None)
        def since(limit, down):
            m.smoke[limit] = (m.smoke.get(limit) or out.now) if room is not None and room.pm25 >= down else None
            return m.smoke[limit]
        began = m.heavy.add(room.pm25 if room else None, out.now)
        if room is None or room.pm25 < SMOKE_GONE:
            m.smoke[HEAVY_SMOKE] = None
        else:
            m.smoke[HEAVY_SMOKE] = m.smoke.get(HEAVY_SMOKE) or began
        heavy = m.smoke[HEAVY_SMOKE]
        since(SMOKE, SMOKE_GONE if heavy or _lasted(m.smoke.get(SMOKE), out.now) else SMOKE)
        if heavy:
            m.smoke[SMOKE] = min(m.smoke[SMOKE], heavy)
        since(SMOKE_NOTIFIED, SMOKE_NOTIFIED)
        if room is None or not (heavy or _lasted(m.smoke[SMOKE], out.now)) or out.empty or "smoke" in m.wanted:
            return None
        strong = _lasted(m.smoke[SMOKE_NOTIFIED], out.now) or (heavy and room.pm25 >= SMOKE_NOTIFIED)
        lasted = _round5(out.now - m.smoke[SMOKE])
        if any(r.kitchen for r in unit.rooms):
            gesture, title = "hood", both(N_("Mettez la hotte"))
        elif room.purifier is False:
            gesture, title = "purify", both(N_("Allumez le purificateur"))
        elif not out.polluted and not m.opened:
            gesture, title = "open", both(N_("Aérez"))
        else:
            return None
        line = both(N_("Les particules restent hautes depuis {n} minutes : {v} µg/m³."), n=lasted, v=round(room.pm25))
        wait, sky = self._sky(m, unit, out, strong, "smoke") if gesture == "open" else (None, None)
        if wait:
            return advice(7, "smoke", "none", "calm", wait, line, room=room.id, kicker=both(N_("Fumée")), note=sky)
        if strong and not room.asleep:
            self._notify(m, unit, out, said, "smoke", room, title,
                         both(N_("{room} : beaucoup de fumée depuis {n} minutes."), room=room.name, n=lasted))
        return advice(4 if strong else 6, "smoke", gesture, "urgent" if strong else "action", title, line, room=room.id,
                      kicker=both(N_("Fumée")), note=sky, wanted=True)

    def _airing(self, m, unit, out):
        """An airing going on: whether it still helps, then « Vous pouvez refermer »."""
        co2 = _co2(unit)
        if not m.opened:
            return self._airing_seen(m, unit, out, co2)
        if "airing" in m.wanted or any(r.asleep for r in unit.rooms if any(w.open for w in r.windows)):
            return None
        rooms = [r for r in unit.rooms if any(w.open for w in r.windows)]
        lasted = out.now - min(o["at"] for o in m.opened.values())
        cooling = out.temperature is not None and out.temperature < COOL_OUTSIDE and any(r.heated for r in rooms)
        if (not cooling and m.air is None) or (lasted < PASSAGE and not m.asked):
            return None
        room, single = rooms[0], len(m.opened) == 1
        kicker = both(N_("Ouverte depuis {n} minutes") if single else N_("Ouvertes depuis {n} minutes"), n=max(1, int(lasted / MINUTE)))
        if co2 is not None:
            falling = _fallen(m, out.now, co2)
            stalled = lasted >= AIRING_TRIED and falling is not None and falling < STALLED
            if co2 >= HIGH_GONE and stalled and (out.raining or (m.gusts and m.gusts[0][1] >= GUSTS)):
                return advice(8, "airing", "keep_open", "calm", both(N_("Laissez ouvert")), both(N_("L’air reste chargé : {v} ppm."), v=ppm(co2)),
                              room=room.id, kicker=kicker, note=both(N_("Le temps est mauvais : surveillez la fenêtre.")))
            if co2 >= HIGH_GONE and stalled:
                return advice(5, "air", "open", "action", both(N_("Ouvrez plus grand")),
                              both(N_("L’air reste chargé : {v} ppm."), v=ppm(co2)), room=room.id, kicker=kicker, wanted=True)
            done = m.closing is not None or (lasted >= AIRING_LEAST and co2 < DONE) or stalled
            if done and co2 < HIGH_GONE:
                line = (both(N_("L’air est renouvelé : {v} ppm."), v=ppm(co2)) if co2 < EPISODE_OVER
                        else both(N_("L’air ne s’améliore plus : {v} ppm."), v=ppm(co2)))
            else:
                m.closing = None
                return advice(8, "airing", "keep_open", "calm", both(N_("Laissez ouvert")),
                              both(N_("L’air se renouvelle : {v} ppm."), v=ppm(co2)), room=room.id, kicker=kicker,
                              note=both(N_("Confort vous dira quand refermer.")))
        else:
            if lasted < (AIRING_FROST if out.temperature is not None and out.temperature < 0 else AIRING_BLIND):
                return advice(8, "airing", "keep_open", "calm", both(N_("Laissez ouvert")), both(N_("Encore quelques minutes.")), room=room.id,
                              kicker=kicker, note=both(N_("Confort vous dira quand refermer.")))
            line = both(N_("C’est assez pour renouveler l’air."))
        m.closing = m.closing or out.now
        return advice(7, "airing", "close", "benefit", both(N_("Vous pouvez refermer")), line, room=room.id, kicker=kicker, wanted=True)

    def _airing_seen(self, m, unit, out, co2):
        """Without a contact, the CO₂ says the window was opened, and when it is enough."""
        if m.seen is None or co2 is None:
            m.done = None
            return None
        room = next(r for r in unit.rooms if r.co2 == co2)
        if co2 >= DONE:
            falling = _fallen(m, out.now, co2)
            if falling is not None and falling < STALLED:
                # Falling no more: closed again, or the room filled up.
                m.seen = m.done = None
                return None
            return advice(8, "airing", "keep_open", "calm", both(N_("Laissez ouvert")), both(N_("Le CO₂ baisse : {v} ppm."), v=ppm(co2)),
                          room=room.id, note=both(N_("Confort vous dira quand refermer.")))
        m.done = m.done or out.now
        if out.now - m.done >= SAID_AFTER_SEEN:
            m.seen = m.done = None
            return None
        return advice(7, "airing", "close", "benefit", both(N_("Vous pouvez refermer")), both(N_("L’air est renouvelé : {v} ppm."), v=ppm(co2)), room=room.id)


# ---- Small readings of a unit ----

def _co2(unit):
    return max((r.co2 for r in unit.rooms if r.co2 is not None), default=None)


def _lasted(since, now, long=SMOKE_LASTS):
    return since is not None and now - since >= long


def _round5(lasted):
    minutes = int(lasted / MINUTE)
    return minutes if minutes < 10 else minutes // 5 * 5


def _fallen(m, now, co2):
    """The share of the CO₂'s excess over fresh air gone in the last ten minutes; None until known."""
    before = next((v for at, v in m.trail if 9 * MINUTE <= now - at <= 13 * MINUTE), None)
    return None if before is None or before <= FRESH else (before - co2) / (before - FRESH)


def _seen(m, unit, out, co2):
    """An airing seen in the CO₂ of a unit that has no window contact."""
    if any(r.windows for r in unit.rooms):
        m.seen = None
        return False
    falling = _fallen(m, out.now, co2)
    if m.seen is None and falling is not None and falling >= SEEN_FALLING:
        m.seen = out.now
    return m.seen is not None


def _usual(past, local):
    """The highest CO₂ of the episodes at this time of day, when they came three days of the last fourteen; else None."""
    now = local.hour + local.minute / 60
    same = []
    for at, highest in past:
        when = datetime.fromisoformat(at)
        gap = abs(when.hour + when.minute / 60 - now)
        if timedelta(0) < local.date() - when.date() <= timedelta(days=HABIT_WINDOW) and min(gap, 24 - gap) < HABIT_HOURS:
            same.append((when.date(), highest))
    return max(h for _, h in same) if len({day for day, _ in same}) >= HABIT_DAYS else None


def _windows(found):
    """« Fenêtre Salon est ouverte. », « 3 ouvertures : Fenêtre Salon, … »."""
    names = [w.name for _, w in found]
    return (both(N_("Ouverte : {name}."), name=names[0]) if len(names) == 1
            else both(N_("Ouvertes : {names}."), names=", ".join(names[:3]) + ("…" if len(names) > 3 else "")))


def nothing(unit: Unit, out: Outside, m: Memory | None = None) -> dict:
    """« Rien à faire »: the normal answer, never without the measure when a limit is passed."""
    rated = [r for r in unit.rooms if r.level["level"] is not None]
    title = both(N_("Rien à faire"))
    if not rated:
        room = unit.rooms[0]
        if room.level["why"] == "unheated":
            return advice(9, "nothing", "none", "calm", title, both(N_("Une pièce non chauffée n’a pas de niveau de confort.")), room=room.id)
        return advice(9, "nothing", "check_sensors", "neutral", both(N_("Mesures en attente")),
                      both(N_("Les capteurs de la pièce ne répondent pas.")), room=room.id)
    room = max(rated, key=lambda r: r.level["level"])
    level = room.level
    parts = level["parts"]
    if not level["level"]:
        if "air" in level["unmeasured"]:
            line = both(N_("La température est bonne. L’air n’est pas mesuré."))
        elif "temperature" in level["unmeasured"]:
            line = both(N_("L’air est bon. La température n’est pas mesurée."))
        else:
            line = both(N_("La température et l’air sont bons."))
        return advice(9, "nothing", "none", "calm", title, line, room=room.id)
    cause, n = level["cause"], level["level"]
    if cause in ("cold", "hot"):
        t = float(round(parts["temperature"]["value"], 1))
        words = {"cold": (N_("Il fait un peu frais : {t} °C."), N_("Il fait froid : {t} °C."), N_("Il fait très froid : {t} °C.")),
                 "hot": (N_("Il fait un peu chaud : {t} °C."), N_("Il fait chaud : {t} °C."), N_("Il fait très chaud : {t} °C."))}[cause]
        line = both(words[n - 1], t=t)
        if cause == "cold" and room.heating:
            line = {k: line[k] + " " + v for k, v in both(N_("Le chauffage tourne.")).items()}
    elif cause == "co2":
        line = both((N_("L’air est un peu chargé : {v} ppm de CO₂."), N_("L’air est chargé : {v} ppm de CO₂."), N_("L’air est très chargé : {v} ppm de CO₂."))[n - 1],
                    v=ppm(parts["co2"]["value"]))
        if n >= 2:
            why = (N_("Confort ne réveille personne pour ça.") if room.asleep else N_("La maison est vide.") if out.empty
                   else N_("Vous avez dit que c’est voulu.") if m is not None and "air" in m.wanted else None)
            if why:
                line = {k: line[k] + " " + v for k, v in both(why).items()}
    elif cause == "pm25":
        line = both(N_("Il y a de la fumée : {v} µg/m³ de particules."), v=round(parts["pm25"]["value"]))
    elif cause in ("humid", "dry"):
        line = both(N_("L’air est très humide depuis plus de deux heures : {v} %.") if cause == "humid"
                    else N_("L’air est très sec depuis plus de deux heures : {v} %."), v=round(parts["humidity"]["value"]))
    else:
        line = both(N_("Des odeurs, plus que d’habitude."))
    return advice(9, "nothing", "none", "calm", title, line, room=room.id, about=about(FELT.get(cause, cause), room))


def home_advice(units: list[tuple[str, dict]], levels: list[tuple[str, dict, dict]]) -> dict | None:
    """The home's advice: the first true among its units (name, advice); else « Rien à faire », with the least comfortable
    room (name, level, its own advice) when one is uncomfortable; one where nobody is comes after the others."""
    if not units:
        return None
    name, first = min(units, key=lambda u: u[1]["rank"])
    if first["subject"] != "nothing":
        return {**first, "place": name}
    from .words import measure, state
    rated = [r for r in levels if r[1]["level"] is not None]
    if not rated:
        return {**first, "place": None, "mood": "calm" if first["mood"] == "calm" else "neutral"}
    title = both(N_("Rien à faire"))
    room, worst, own = max(rated, key=lambda r: (r[1]["level"] >= 2, not r[1].get("nobody"), r[1]["level"]))
    if worst["level"] < 2:
        line = (both(N_("Toutes les pièces sont confortables.")) if worst["level"] == 0
                else both(N_("Toutes les pièces sont confortables ou acceptables.")))
    else:
        line = both(N_("{room} : {state}, {measure}."), room=room, state=state(worst), measure=measure(worst))
    return {**advice(9, "nothing", "none", "calm", title, line, about=own.get("about") if worst["level"] >= 2 else None), "place": None}

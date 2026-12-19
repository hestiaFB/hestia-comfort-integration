"""The card's memory (docs/ETAT-DES-LIEUX-MOTEUR.md § 4-5): what is shown changes on an event, never because
a timer ran out.

Ten days of the house (6 to 16 November): 43 advices came and went within the hour with no window touched; of 47
airings asked, 39 were taken back unfollowed, most of them half an hour after they were shown, when the banner's hold
(HOLD_MINUTES) ran out, to come back five minutes later. The calculation started afresh every five minutes; some thirty
holds, eleven of them timers, each added by a day's fix, tried to keep what had been said.

Here, four families, one memory:
- a slot's gesture (advisor/slots.py): planned once when the slot begins, shown until it is followed or its moment is
  past, never asked again within the slot;
- an urgency, at any hour, on a measure: it enters above its threshold two steps in a row, leaves under a lower one
  (a band), and once left unfollowed PATIENCE minutes is put aside ASIDE minutes, unless its measure gets clearly worse;
- an answer to a gesture: a window open for more than OPEN_LEAST is the household there — said only when it helps;
- the safety (the rain, the gusts, the alarm, the stove): at once, as before.
The humidity is judged on the room's own normal (advisor/identity.py): the Chambre P lives at 75-80 %.
"""
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timedelta

from .decide import DEVICES, Decision, Gesture, effect
from .proof import PROVEN, SUPPOSED

# Urgencies measured: (enter, leave). A band, never on and off around one value.
URGENT = {"co2": (1400.0, 1100.0), "particles": (25.0, 15.0), "voc": (250.0, 150.0)}
# The humidity: HUMID_ENTER points above the room's own normal to enter, never under HUMID_FLOOR; back within
# HUMID_LEAVE of it to leave; and the outside drier by DRIER g/m³ at least, or an airing does not dry the room.
HUMID_ENTER, HUMID_LEAVE, HUMID_FLOOR, DRIER = 8.0, 3.0, 70.0, 2.0
# Steps in a row above its threshold for an urgency to be shown: a measure alone shows nothing.
ENTER_STEPS = 2
# Minutes an urgency waits to be followed, then minutes it is put aside; it comes back before if its measure gets
# worse by WORSE.
PATIENCE, ASIDE = 45, 120
WORSE = {"co2": 300.0, "particles": 10.0, "voc": 100.0, "humidity": 5.0}
# Minutes an urgency put aside stays so, however its measure goes: a VOC put aside at 12 h, back at 12 h 11 for a peak of
# cooking that had passed by 12 h 30 (bilan of 17 November).
ASIDE_LEAST = 60
# Minutes after an urgency ends (its measure back under its bound, or the airing followed done) before another one may
# be shown, unless its measure is worse than its threshold by WORSE: the kitchen's particles at 13 h 32, then its VOC
# at 13 h 42, five minutes after (Salon · Cuisine, 27 November: five requests that day for an aim of one or two).
REST = 60
# The order urgencies are said in when several are on.
ORDER = ("co2", "particles", "voc", "humidity")
# A window open less than this (seconds) does not count for comfort: someone going through. The safety acts at once.
OPEN_LEAST = 60
# A slot's gesture stays until its slot ends, unless followed (bilan of 17 November: « Aérez 10 min » planned at 7 h 04,
# gone at 7 h 49, before anyone was up to see it).
# An airing this long or more is one the day's list says done (« Aérée 15 min à 9 h 05 : 68 % → 61 % »).
DONE_LEAST = 3
# The measures that come down as one airs: an airing for them followed is judged on them as it goes (`Board.under_way`);
# still above their mark at its end, it goes on EXTEND minutes more.
FAST = ("co2", "particles", "voc", "humidity")
EXTEND = 5
# Windows shut and opened again within this many minutes: the same airing goes on, its reason and countdown kept (Salon ·
# Cuisine, 20 November: the west window, then the French windows, then the kitchen's, from 8 h 38 to 8 h 41).
RESUME = 3
# The share of the best gesture's effect the gesture an urgency first asked must still do to stay asked (moteur 3.23.2).
KEEP_SHARE = 0.5
# The gestures an urgency may ask: open the windows now, or run a device.
URGENT_KINDS = ("open", "open_more", "boost", "purify")


def thresholds(subject: str, normal: float | None) -> tuple[float, float] | None:
    """(enter, leave) for `subject`; for the humidity, on the room's own normal, None while it is not known."""
    if subject in URGENT:
        return URGENT[subject]
    if subject == "humidity":
        if normal is None:
            return None
        return max(HUMID_FLOOR, normal + HUMID_ENTER), normal + HUMID_LEAVE
    return None


@dataclass
class Urgent:
    since: datetime | None = None        # shown since then; None while not shown
    above: int = 0                       # steps in a row above its threshold, not shown yet
    aside_until: datetime | None = None
    aside_value: float | None = None
    aside_since: datetime | None = None  # put aside then: not back before ASIDE_LEAST minutes


@dataclass
class Plan:
    """A slot's gesture, as planned when the slot began (advisor/slots.py)."""
    slot: str                            # the slot's key, « 2026-11-16/apres_midi »
    at: datetime                         # when it was planned
    until: datetime                      # shown until then, unless followed
    gesture: Gesture                     # its moment (`after`) counted from `at`; Gesture("nothing"): nothing this slot
    words: dict = field(default_factory=dict)   # title, line, why, try, subject: said as planned
    trial: bool = False                  # only to try (« À essayer »)
    done: bool = False                   # followed: a window opened for it

    def moment(self) -> datetime:
        return self.at + timedelta(minutes=self.gesture.after or 0)

    def left(self, now: datetime) -> Gesture:
        """The gesture as it stands now: its moment counted down."""
        after = max(0.0, (self.moment() - now).total_seconds() / 60)
        return replace(self.gesture, after=round(after) if after >= 5 else None)


def _plain(value):
    if isinstance(value, datetime):
        return value.isoformat()
    return value


def _when(value):
    return datetime.fromisoformat(value) if value else None


def _stale(plan: dict) -> bool:
    """A slot's plan kept by a version that did not yet say how it reads once its moment has come (`title_now` since
    3.1.0b19, `try_now` since 3.1.2 for one to try):
    planned again for what is left of its slot. Kept, its promise kept its hour past it (maison, Chambre A, 21 November:
    « l'humidité devrait passer à 58 % vers 8 h 15 » at 10 h 57, after the update from 3.1.0b18)."""
    words = plan.get("words") or {}
    return (plan.get("gesture") or {}).get("kind", "nothing") != "nothing" and not plan.get("done") \
        and ("try_now" if plan.get("trial") else "title_now") not in words


class Board:
    """One room's card memory: its urgencies, its slot's plan, the subject said while calm."""

    def __init__(self):
        self.urgent: dict[str, Urgent] = {}
        # When the last urgency shown ended: none other before REST minutes, unless clearly worse.
        self.ended: datetime | None = None
        self.plan: Plan | None = None
        self.calm: str | None = None
        # « Humidité 78 % : normal pour cette pièce » said last step: kept within EDGE of its bound (`room/advice.py`).
        self.calm_normal = False
        # The gesture each urgency asked, (kind, minutes): said again when it waits (`aside_urgent`).
        self.asked: dict[str, tuple] = {}
        # The household's day (the card's « Maintenant, puis »): its key, what was done or missed, what is likely later.
        self.day: str | None = None
        self.today: list[dict] = []
        self.likely: list[dict] = []
        self.likely_for: str | None = None
        # The airing under way: when it began, the measures then, what it was for.
        self.airing: dict | None = None
        # The airing just shut, with its reason: taken up again if the windows open again within RESUME minutes.
        self.paused: dict | None = None
        # The measures above their urgency's threshold that no gesture is proven to lower in this room: {subject: value},
        # said as a fact in « À savoir », never on the banner (moteur 3.25.0, `urgent_now`).
        self.unproven: dict[str, float] = {}

    # The urgencies.
    def urgent_now(self, measures: dict, normal_humidity: float | None, drier: float | None, opened: bool,
                   now: datetime, proven: frozenset | None = None) -> tuple[str, float] | None:
        """The urgency shown now, (subject, measure), or None. `measures`: {subject: value}; `drier`: g/m³ the outside
        air holds less than the room's; `opened`: the household airing the room now (an urgency followed); `proven`: the
        subjects a gesture is proven to lower in this room (advisor/proof.py), None for all of them.

        One rule (Frank, 19 December: « un geste n'arrive dans la bannière que si son effet est prouvé dans cette pièce,
        urgences comprises ; sinon, c'est un fait dans « À savoir » »): a measure above its threshold that no gesture is
        proven to lower is no urgency, it is kept in `unproven` for « À savoir ». At the house, airing the Salon · Cuisine
        during a meal raised its VOC (−36 forecast, +20 measured over six airings): 49 VOC urgencies in 14 days, followed
        by none of the effects announced."""
        self.unproven = {}
        for subject in ORDER:
            value = measures.get(subject)
            limits = thresholds(subject, normal_humidity)
            u = self.urgent.setdefault(subject, Urgent())
            if value is None or limits is None:
                u.since, u.above = None, 0
                continue
            enter, leave = limits
            if proven is not None and subject not in proven:
                u.since, u.above, u.aside_until, u.aside_value, u.aside_since = None, 0, None, None, None
                self.asked.pop(subject, None)
                if value >= enter:
                    self.unproven[subject] = value
                continue
            if u.since is not None:
                if value < leave:
                    # Over: the gesture it asked is forgotten, a next urgency chooses its own (`urgent_decision`).
                    u.since, u.above = None, 0
                    self.asked.pop(subject, None)
                    self.ended = now
                elif opened:
                    # Being followed: its patience starts again once the window is shut.
                    u.since = now
                elif now - u.since >= timedelta(minutes=PATIENCE):
                    u.since, u.above = None, 0
                    u.aside_until, u.aside_value, u.aside_since = now + timedelta(minutes=ASIDE), value, now
                continue
            useful = subject != "humidity" or (drier is not None and drier >= DRIER)
            u.above = u.above + 1 if value >= enter and useful else 0
            resting = u.aside_since is not None and now - u.aside_since < timedelta(minutes=ASIDE_LEAST)
            aside = u.aside_until is not None and now < u.aside_until and (
                resting or value < (u.aside_value or 0) + WORSE[subject])
            rest = (self.ended is not None and now - self.ended < timedelta(minutes=REST)
                    and value < enter + WORSE[subject])
            if u.above >= ENTER_STEPS and not aside and not rest:
                u.since, u.aside_until, u.aside_value, u.aside_since = now, None, None, None
        shown = [(s, measures[s]) for s in ORDER if (u := self.urgent.get(s)) and u.since is not None]
        return shown[0] if shown else None

    def aside(self, now: datetime) -> dict:
        """The urgencies put aside now: {subject: until}."""
        return {s: u.aside_until for s, u in self.urgent.items() if u.aside_until is not None and now < u.aside_until}

    def put_aside(self, subject: str, until: datetime, value: float | None):
        """« Pas maintenant » on an urgency."""
        u = self.urgent.setdefault(subject, Urgent())
        u.since, u.above, u.aside_until, u.aside_value = None, 0, until, value

    # The slot's plan.
    def needs_plan(self, slot_key: str) -> bool:
        return self.plan is None or self.plan.slot != slot_key

    def set_plan(self, slot_key: str, now: datetime, slot_end: datetime, gesture: Gesture, words: dict, trial: bool):
        self.close_missed(now)
        self.plan = Plan(slot_key, now, slot_end, gesture, dict(words), trial)

    def plan_shown(self, now: datetime) -> Plan | None:
        """The slot's gesture to show now: planned, not followed, its moment not past."""
        p = self.plan
        if p is None or p.done or p.gesture.kind == "nothing" or now >= p.until:
            return None
        return p

    def followed(self):
        """The household did the slot's gesture (a window opened while it was shown)."""
        if self.plan is not None:
            self.plan.done = True

    def close_missed(self, now: datetime):
        """A slot's gesture whose slot ended unfollowed: in the day's list, « pas fait », without reproach."""
        p = self.plan
        if p is not None and not p.done and p.gesture.kind != "nothing" and now >= p.until:
            self.today.append({"at": p.moment().isoformat(), "genre": "rate", "kind": p.gesture.kind, "minutes": p.gesture.minutes})
            p.done = True

    # The household's day.
    def new_day(self, key: str):
        """A new day (the morning slot's date): yesterday's list goes."""
        if key != self.day:
            self.day, self.today, self.likely = key, [], []

    def set_likely(self, slot_key: str, items: list[dict]):
        """The gestures the later slots will likely ask: [{at, kind, minutes, slot, subject}], from the slot `slot_key`."""
        self.likely, self.likely_for = list(items), slot_key

    def start_airing(self, now: datetime, measures: dict, subject: str | None, minutes: int | None = None,
                     reason: str | None = None):
        """The windows opened. `reason`: what the household followed — an urgency (« urgence »), the slot's gesture
        (« creneau »), an airing shown (« conseil ») — or None, opened of its own accord; `minutes`: how long it was asked
        for, None for « Ouvrez ». Opened again within RESUME minutes of being shut, the same airing goes on."""
        if self.airing is not None:
            return
        p, self.paused = self.paused, None
        if p is not None and now - datetime.fromisoformat(p["ended"]) <= timedelta(minutes=RESUME):
            self.airing = {k: v for k, v in p.items() if k != "ended"}
            # Not two airings in the day's list for one.
            self.today = [t for t in self.today if not (t.get("genre") == "fait" and t.get("at") == p["since"])]
            return
        self.airing = {"since": now.isoformat(), "before": dict(measures), "subject": subject, "minutes": minutes,
                       "reason": reason, "extra": 0}

    def resumable(self, now: datetime) -> bool:
        """Whether windows opened now take up the airing just shut (`start_airing`): then they count at once."""
        return self.paused is not None and now - datetime.fromisoformat(self.paused["ended"]) <= timedelta(minutes=RESUME)

    def under_way(self, now: datetime, value: float | None, leave: float | None, longest: int) -> dict | None:
        """The airing followed, as the card says it (Frank, 20 November: « Pendant une aération lancée pour une raison,
        la carte garde cette raison avec un compte à rebours ; elle ne dit jamais « Rien à faire » tant que la raison
        n'est pas réglée »). None for windows opened of the household's own accord. Otherwise {"state", "end", "minutes"}:
        « running » until its end, « resolved » once the measure it was for is back under `leave` (CO₂, particles, VOC
        and an urgency's humidity: measured as they go), « done » at its end. A fast measure still above `leave` at the end
        gets EXTEND minutes more, up to `longest` minutes in all (the household's longest airing)."""
        a = self.airing
        if a is None or not a.get("reason"):
            return None
        since = datetime.fromisoformat(a["since"])
        spent = (now - since).total_seconds() / 60
        subject = a.get("subject")
        if leave is not None and value is not None and value < leave:
            return {"state": "resolved", "end": None, "minutes": spent}
        if a.get("minutes") is None:
            return {"state": "running", "end": None, "minutes": spent}
        planned = a["minutes"] + a.get("extra", 0)
        # Late by less than a step: the steps are not exactly five minutes apart.
        while spent >= planned - 0.5 and leave is not None and value is not None and subject in FAST \
                and planned + EXTEND <= max(longest, a["minutes"]):
            a["extra"] = a.get("extra", 0) + EXTEND
            planned += EXTEND
        end = since + timedelta(minutes=planned)
        if spent >= planned - 0.5:
            return {"state": "done", "end": end, "minutes": spent}
        return {"state": "running", "end": end, "minutes": spent}

    def end_airing(self, now: datetime, measures: dict):
        """The windows shut: an airing of DONE_LEAST minutes or more joins the day's list, with what it did. One shut
        sooner was not the slot's gesture done: the slot asks it again (its moment and its words as planned)."""
        a, self.airing = self.airing, None
        if a is None:
            return
        if a.get("reason"):
            self.paused = {**a, "ended": now.isoformat()}
        since = datetime.fromisoformat(a["since"])
        minutes = (now - since).total_seconds() / 60
        if minutes < DONE_LEAST:
            if a.get("reason") == "creneau" and self.plan is not None and self.plan.gesture.kind != "nothing":
                self.plan.done = False
            return
        subject = a.get("subject") or "humidity"
        before, after = a["before"].get(subject), measures.get(subject)
        self.today.append({"at": a["since"], "genre": "fait", "kind": "open", "minutes": round(minutes), "subject": subject,
                           "before": before, "after": after})

    # Kept across a restart.
    def state(self) -> dict:
        plan = None
        if self.plan is not None:
            p = self.plan
            plan = {"slot": p.slot, "at": p.at.isoformat(), "until": p.until.isoformat(), "gesture": asdict(p.gesture),
                    "words": p.words, "trial": p.trial, "done": p.done}
        return {"urgent": {s: {k: _plain(v) for k, v in asdict(u).items()} for s, u in self.urgent.items()},
                "plan": plan, "calm": self.calm, "calm_normal": self.calm_normal, "asked": {s: list(v) for s, v in self.asked.items()},
                "day": self.day, "today": self.today, "likely": self.likely, "likely_for": self.likely_for,
                "airing": self.airing, "paused": self.paused, "ended": _plain(self.ended)}

    def load(self, state: dict | None):
        state = state or {}
        self.urgent = {s: Urgent(_when(u.get("since")), u.get("above", 0), _when(u.get("aside_until")), u.get("aside_value"),
                                 _when(u.get("aside_since")))
                       for s, u in (state.get("urgent") or {}).items()}
        if (p := state.get("plan")) and not _stale(p):
            self.plan = Plan(p["slot"], _when(p["at"]), _when(p["until"]), Gesture(**p["gesture"]), p.get("words") or {},
                             p.get("trial", False), p.get("done", False))
        self.calm = state.get("calm")
        self.calm_normal = bool(state.get("calm_normal"))
        self.asked = {s: tuple(v) for s, v in (state.get("asked") or {}).items()}
        self.day, self.today, self.likely = state.get("day"), list(state.get("today") or []), list(state.get("likely") or [])
        self.airing = state.get("airing")
        self.paused = state.get("paused")
        self.likely_for = state.get("likely_for")
        self.ended = _when(state.get("ended"))


def held_back(gesture: Gesture, safe: frozenset) -> bool:
    """Whether a safety rule (advisor/safety.py `forbidden`) takes `gesture` away now, as advisor/decide.py does: then, and
    only then, « Gardez fermé : il pleut » is said instead of it. A safety that blocks nothing the room needs is said in
    « À savoir »: « il pleut », « mode absence » and « rien de mieux » took turns 6 to 23 times a day under « Rien à faire »
    in each room (bilan of 18 November)."""
    if "absent" in safe and (gesture.kind.startswith("heat_") or gesture.kind.removesuffix("_off") in DEVICES):
        # Nobody home to see to the heating either: the slot's « Remettez le chauffage à 20 °C » stayed from 8 h to 15 h
        # with the alarm away (Frank, 23 November). Held back as decide() leaves it out.
        return True
    if gesture.kind not in ("open", "open_more"):
        return False
    if safe & {"open", "absent", "rain_likely"}:
        return True
    if gesture.kind == "open_more" and "open_more" in safe:
        return True
    return gesture.kind == "open" and gesture.minutes is None and "open_long" in safe


# The rules that speak at once, whatever else is on: a fact measured or a safety (advisor/decide.py).
SAFE_RULES = ("safety", "ineffective", "overheat", "pollen")


def choose(decision: Decision, airing_now: bool, asked: Decision | None, plan: Plan | None, put_aside, air: float,
           minimum: float) -> str:
    """The family of what the card shows: the safety first; the household airing now (an answer, urgent when the airing
    takes the room under its range); an urgency measured (`asked`, `urgent_decision`); the slot's gesture, unless it was
    answered « Pas maintenant »; otherwise « Rien à faire » (« calme »)."""
    if decision.rule in SAFE_RULES:
        return "securite"
    if airing_now:
        return "urgence" if decision.gesture.kind == "close" and air < minimum else "reponse"
    if asked is not None:
        return "urgence"
    if plan is not None and plan.gesture.kind not in put_aside:
        return "creneau"
    return "calme"


def _proven(gesture: Gesture, subject: str, proof: dict | None) -> bool:
    """Whether `gesture`'s effect on `subject` is proven in the room (advisor/proof.py); None: all are."""
    return proof is None or proof.get(effect(gesture, subject), SUPPOSED) == PROVEN


def proven_subjects(proof: dict | None) -> frozenset | None:
    """The urgencies' subjects some gesture (the windows, the boost, the purifier) is proven to lower; None: all of them."""
    if proof is None:
        return None
    return frozenset(s for s in ORDER if any(proof.get(key) == PROVEN for key in (s, f"boost:{s}", f"purify:{s}")))


def urgent_decision(decision: Decision, subject: str, value: float, proof: dict | None,
                    before: tuple | None = None) -> Decision | None:
    """The gesture an urgency asks, from the scenarios simulated this step: of the airings now and the devices, the
    cheapest that lowers `subject`, the shortest of those that do nearly as much. None when none lowers it (the outside
    is no better). `before`: the (kind, minutes) this urgency asked at the last step, kept while it still does nearly as
    much — « Aérez 30, 25, 20, 25 min » in 35 minutes (labo, Chambre P, 18 November)."""
    scenarios = decision.scenarios
    nothing = scenarios.get(Gesture("nothing"))
    if not nothing:
        return None
    term = "humidity" if subject == "humidity" else subject
    helping = [g for g, c in scenarios.items() if g.kind in URGENT_KINDS and not g.after
               and c.get(term, 0.0) < nothing.get(term, 0.0) and _proven(g, term, proof)]
    if not helping and before is not None:
        # The urgency already asked a gesture: kept while it does no worse than doing nothing, the measure still above
        # its leave mark (`Board.urgent_now`). A forecast that sees the measure falling by itself one step, and not the
        # next, made the card go « Aérez 5 min », « Rien à faire », « Aérez 5 min » in ten minutes, windows shut
        # (labo, Salon · Cuisine, 21 November at 8 h 56: particles « sous 15 vers 9 h 20 », still 26 and 34 then).
        kept = next((g for g in scenarios if g.kind in URGENT_KINDS and not g.after and (g.kind, g.minutes) == tuple(before)
                     and scenarios[g].get(term, 0.0) <= nothing.get(term, 0.0) and _proven(g, term, proof)), None)
        helping = [kept] if kept is not None else []
    if not helping:
        return None
    best = min(helping, key=lambda g: scenarios[g]["total"])
    most = nothing[term] - scenarios[best][term]
    near = [g for g in helping if g.kind == best.kind and nothing[term] - scenarios[g][term] >= 0.8 * most]
    chosen = min(near, key=lambda g: (g.minutes or 10_000, scenarios[g]["total"]))
    if before is not None:
        # The gesture first asked stays the urgency's while it still does half as much as the best: « Aérez 5 min côté
        # Cuisine », 10 min, « 20 min côté Salon », then the purifier, within the same hour (Salon · Cuisine, 2 December,
        # 7 h 05 to 8 h 05). Doing far less, the same kind of gesture is preferred to another one.
        same = next((g for g in helping if (g.kind, g.minutes) == tuple(before)
                     and nothing[term] - scenarios[g][term] >= KEEP_SHARE * most), None)
        alike = [g for g in helping if g.kind == before[0] and nothing[term] - scenarios[g][term] >= 0.8 * most]
        chosen = same or (min(alike, key=lambda g: (g.minutes or 10_000, scenarios[g]["total"])) if alike else chosen)
    found = (proof or {}).get(effect(chosen, term), SUPPOSED) if proof is not None else PROVEN
    return Decision(chosen, nothing["total"] - scenarios[chosen]["total"], "urgent", scenarios, decision.paths,
                    level=found, measured={subject: value})

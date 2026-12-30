"""Invented rooms, as the real engine describes them: the cards' preview and their tests read card/preview/exemples.json.

    python3 card/preview/exemples.py            writes the file again after a change of the engine

A room's view is put together here as coordinator.py does it (tests/test_card_examples.py checks that both have the same
keys). No Home Assistant, no measure of a real home. The date is fixed: the file only moves when the engine does.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "custom_components" / "hestia_comfort"))

from engine import level as levels, words  # noqa: E402
from engine.house import House, Outside, Room, Unit, Window, home_advice  # noqa: E402
from engine.household import Sleep  # noqa: E402
from engine.journal import MEASURES, PER_DAY, SLOT, Journal, RoomNights, summary  # noqa: E402

VIEW_VERSION = 2
NOON = datetime(2026, 12, 20, 13, 20, tzinfo=timezone.utc)


@dataclass
class Example:
    """One invented room: its measures now, its windows, and what its days looked like."""
    id: str
    title: str
    temperature: float | None = None
    co2: float | None = None
    pm25: float | None = None
    voc: float | None = None
    humidity: float | None = None
    bedroom: bool = False
    kitchen: bool = False
    heated: bool = True
    heating: bool | None = None
    windows: tuple = ()                 # names; the first `open` ones are open
    open: int = 0
    opened_since: int = 0               # minutes
    before: dict = field(default_factory=dict)      # its measures before the last minutes (an airing going on)
    evening: float = 900                # the CO₂ of its evenings
    night: float = 800                  # the CO₂ of its nights
    cold: float = 0                     # degrees less at night


def measured(room, day, slot):
    """The slot of an ordinary day: a night, an empty morning, an evening."""
    hour = slot * SLOT / 60
    asleep = hour >= 23 or hour < 7
    co2 = None if room.co2 is None else room.night if asleep and room.bedroom else room.evening if 19 <= hour < 22.5 and not room.bedroom else 620
    temperature = None if room.temperature is None else room.temperature - (room.cold if asleep else 0) - (0.6 if 7 <= hour < 9 else 0)
    if day % 3 == 0 and co2 and not asleep:
        co2 = 640
    return [temperature, co2, None if room.pm25 is None else 8, None if room.voc is None else 100, room.humidity]


def journal(room, now, nights):
    book, today = Journal(), now.date()
    for back in range(7, -1, -1):
        day = today - timedelta(days=back)
        last = (now.hour * 60 + now.minute) // SLOT if back == 0 else PER_DAY
        for slot in range(last):
            values = measured(room, back, slot)
            if back == 0 and slot >= last - 4 and room.co2:
                values[1] = room.co2 if not room.before else room.before.get("co2", room.co2)
            book.put(day.isoformat(), slot, values, nights)
        book.keep_voc((day + timedelta(days=1)).isoformat())
    book.tidy(today, nights)
    return book


def lived(room, book, now):
    week = summary([("", book.lines(now.date()))])
    last = book.nights[0] if room.bedroom and book.nights else None
    return {"today": book.today(now), "night": {**last, "words": words.night(last)} if last else None,
            "nights": [{k: n[k] for k in ("day", "letter", "cause", "strong", "temperature", "co2")} for n in book.nights] if room.bedroom else [],
            "week": {"days": book.week(now.date()), **week, "words": words.week(week)} if week else None}


def label(humidity):
    return None if humidity is None else "dry" if humidity < 40 else "humid" if humidity > 60 else "normal"


def home(rooms, *, now=NOON, outdoor=6.0, empty=False, raining=False, gust=None, unit=None, passed=60):
    """The home's feed: every room's view, and the synthesis. `passed`: minutes the engine lived before `now`."""
    house, nights = House(), {r.id: RoomNights(Sleep(), r.bedroom, r.heated) for r in rooms}
    memories, books, views, found = {r.id: levels.Memory() for r in rooms}, {r.id: journal(r, now, nights[r.id]) for r in rooms}, [], {}
    for back in range(passed, -1, -1):
        at = now - timedelta(minutes=back)
        facts, out = {}, Outside(at, at, temperature=outdoor, raining=raining, gust=gust, empty=empty)
        for r in rooms:
            seen = {k: getattr(r, k) for k in ("temperature", "co2", "pm25", "voc")}
            opened = r.open if back <= r.opened_since else 0
            if r.before:
                # From what it was before the opening to what it is now, minute by minute.
                part = 1 - back / max(1, r.opened_since) if opened else 0
                seen.update({k: v + (getattr(r, k) - v) * part for k, v in r.before.items()})
            asleep = nights[r.id].asleep(at.date().isoformat(), (at.hour * 60 + at.minute) // SLOT)
            judged = levels.judge(memories[r.id], at, **seen, voc_usual=books[r.id].usual_voc(at.date().isoformat()), asleep=asleep, heated=r.heated,
                                  humidity=r.humidity, humidity_lasts=books[r.id].lasting)
            books[r.id].trends(at, judged["parts"])
            judged["nobody"] = bool(judged["level"]) and empty
            facts[r.id] = (judged, seen, asleep, Room(
                r.id, r.title, judged, temperature=seen["temperature"], co2=seen["co2"], pm25=seen["pm25"], heated=r.heated, heating=r.heating, bedroom=r.bedroom,
                kitchen=r.kitchen, asleep=asleep, windows=[Window(f"binary_sensor.{r.id}_{n}", name, n < opened) for n, name in enumerate(r.windows)]))
        for r in rooms:
            shared = [x for x in rooms if unit and x.id in unit[1]] if unit and r.id in unit[1] else [r]
            found[r.id], _ = house.step(Unit(shared[0].id, unit[0] if len(shared) > 1 else r.title, [facts[x.id][3] for x in shared]), out)
    for r in rooms:
        judged, seen, asleep, _ = facts[r.id]
        partners = [x for x in rooms if unit and r.id in unit[1] and x.id in unit[1] and x is not r]
        readings = {k: v for k, v in (("indoor_temperature", seen["temperature"]), ("co2", seen["co2"]), ("pm25", seen["pm25"]), ("voc", seen["voc"]),
                                      ("indoor_humidity", r.humidity), ("outdoor_temperature", outdoor)) if v is not None}
        views.append({
            "version": VIEW_VERSION, "entry_id": r.id, "area_id": r.id, "title": r.title, "computed_at": now.isoformat(),
            "volume": [{"entry_id": x.id, "title": x.title} for x in partners], "volume_name": unit[0] if partners else None, "unit": r.id, "inherited": {},
            "bedroom": r.bedroom, "heated": r.heated, "asleep": asleep,
            "level": {**judged, "state": words.state(judged), "measure": words.measure(judged)}, "advice": found[r.id],
            **lived(r, books[r.id], now), "humidity": {"value": r.humidity, "label": label(r.humidity)},
            "openings": {"total": len(r.windows), "open": list(r.windows[:r.open]),
                         "list": [{"entity_id": f"binary_sensor.{r.id}_{n}", "name": name, "open": n < r.open} for n, name in enumerate(r.windows)],
                         "since": (now - timedelta(minutes=r.opened_since if r.open else 100)).isoformat() if r.windows else None},
            "entities": {"level": f"sensor.{r.id}_niveau", **({"night": f"sensor.{r.id}_nuit"} if r.bedroom else {})},
            "outdoor": outdoor, "observations": {k: {"value": v, "quality": "valid", "source": f"sensor.{r.id}_{k}", "received_at": now.isoformat(),
                                                     "detail": None, "unit": None} for k, v in readings.items()},
            "missing": [], "starting": False, "verdict": {}, "vmc": {"slow": False, "fast": False, "reason": None}, "floor": None})
    week = summary([(r.title, books[r.id].lines(now.date())) for r in rooms])
    return {"version": VIEW_VERSION, "rooms": views, "home": {"advice": home_advice([(v["volume_name"] or v["title"], v["advice"]) for v in views],
                                                                                 [(v["title"], v["level"], v["advice"]) for v in views]),
                                                          "week": {**week, "words": words.week(week)} if week else None}}


def all_examples():
    salon = dict(temperature=21.8, humidity=52, windows=("Baie du salon", "Fenêtre sud", "Fenêtre ouest"), evening=1250)
    others = [Example("bureau", "Bureau", temperature=19.4, co2=760, humidity=48, windows=("Fenêtre du bureau",)),
              Example("cuisine", "Cuisine", temperature=22.0, co2=820, pm25=6, kitchen=True, humidity=50),
              Example("bleue", "Chambre bleue", temperature=20.1, co2=640, bedroom=True, night=880, cold=1.6, humidity=51, windows=("Fenêtre de la chambre",)),
              Example("nord", "Chambre nord", temperature=20.3, co2=690, bedroom=True, night=1780, cold=1.3, humidity=58)]
    garage = Example("garage", "Garage", temperature=9.0, heated=False)
    morning = NOON.replace(hour=7, minute=30)
    return {
        "repas": home([Example("salon", "Salon", co2=1620, **salon), *others, garage]),
        "calme": home([Example("salon", "Salon", co2=690, **salon), *others], now=NOON.replace(hour=16), outdoor=9.5),
        "reveil": home([others[3], others[2]], now=morning, outdoor=4.0),
        "refermer": home([Example("salon", "Salon", co2=790, open=1, opened_since=9, before={"co2": 1620}, **{**salon, "temperature": 20.6})]),
        "aeration": home([Example("salon", "Salon", co2=1240, open=1, opened_since=5, before={"co2": 1620}, **salon)]),
        "oubliee": home([Example("bleue", "Chambre bleue", temperature=16.2, before={"temperature": 19.2}, heating=True, open=1, opened_since=50, windows=("Fenêtre de la chambre",))],
                        now=NOON.replace(hour=9, minute=50), outdoor=3.0, passed=90),
        "fumee": home([Example("cuisine", "Cuisine", temperature=22.4, co2=780, pm25=52, voc=170, kitchen=True, humidity=55)], now=NOON.replace(hour=19, minute=40), passed=25),
        "pluie": home([Example("sud", "Chambre sud", temperature=20.4, co2=600, bedroom=True, open=1, opened_since=4, windows=("Fenêtre sud",)), others[0]], raining=True, outdoor=12.0),
        "thermometre": home([Example("amis", "Chambre d’amis", temperature=20.4, bedroom=True)], outdoor=8.0),
        "canicule": home([Example("salon", "Salon", temperature=28.6, co2=700, humidity=45)], now=NOON.replace(month=7), outdoor=33.0),
        "vent": home([Example("salon", "Salon", co2=1620, **salon)], gust=51.0),
        "tempete": home([Example("salon", "Salon", co2=1620, **salon)], gust=72.0),
        "humide": home([Example("nord", "Chambre nord", temperature=20.6, co2=690, bedroom=True, night=880, cold=1.0, humidity=76, windows=("Fenêtre nord",)),
                        Example("bleue", "Chambre bleue", temperature=20.4, co2=640, bedroom=True, humidity=66)]),
        "vide": home([Example("bleue", "Chambre bleue", temperature=17.1, co2=620, bedroom=True), Example("salon", "Salon", **{**salon, "temperature": 17.8})], empty=True),
        "partage": home([Example("salon", "Salon", co2=1620, **salon), others[1]], unit=("Salon · Cuisine", ("salon", "cuisine"))),
        "muets": home([Example("salon", "Salon")]),
    }


def main():
    assert len(MEASURES) == 5
    path = Path(__file__).with_name("exemples.json")
    path.write_text(json.dumps(all_examples(), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(path.name, "écrit")


if __name__ == "__main__":
    main()

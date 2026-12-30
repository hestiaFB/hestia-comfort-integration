"""When the home sleeps and when it is empty, as its people set it (« Réglages du foyer »)."""
from dataclasses import dataclass
from datetime import datetime, time, timedelta
import re
import unicodedata


@dataclass(frozen=True)
class Sleep:
    start: time = time(22, 0)
    end: time = time(7, 0)
    # Waking up on Saturdays and Sundays, when the household sleeps in; None: as in the week.
    weekend_end: time | None = None

    @classmethod
    def of(cls, *settings: dict | None) -> "Sleep":
        """From the home's setting then the room's (the room's wins): {"debut": "22:30", "fin": "06:45", "fin_weekend": "09:00"}."""
        merged = {}
        for setting in settings:
            merged.update((setting or {}).get("sommeil") or {})
        read = lambda key, default: time.fromisoformat(merged[key]) if merged.get(key) else default
        return cls(read("debut", cls.start), read("fin", cls.end), read("fin_weekend", None))

    def end_on(self, day) -> time:
        return self.weekend_end if self.weekend_end is not None and day.weekday() >= 5 else self.end

    def asleep(self, local: datetime) -> bool:
        now, end = local.time(), self.end_on(local.date())
        return (self.start <= now or now < end) if self.start > self.end else self.start <= now < end

    def night(self, day) -> tuple[datetime, datetime]:
        """The night that ends on `day` (a date): its start and its end, local and without a time zone."""
        end = datetime.combine(day, self.end_on(day))
        start = datetime.combine(day, self.start)
        return (start if start < end else start - timedelta(days=1)), end


def empty_day(foyer: dict | None, local: datetime) -> bool:
    """The home said empty now: a weekday, within the hours set (« En semaine, dans la journée, la maison est vide »)."""
    hours = (foyer or {}).get("journee_vide")
    if not isinstance(hours, dict) or not hours.get("de") or not hours.get("a") or local.weekday() >= 5:
        return False
    return time.fromisoformat(hours["de"]) <= local.time() < time.fromisoformat(hours["a"])


# What a room is for, when « Usage » is not set in its page: its name in the languages Confort speaks, corrected there.
USES = (("bedroom", r"\b(chambres?|chbre|dortoir|bed ?rooms?|nursery|guest ?room)\b"), ("kitchen", r"\b(cuisine|kitchen)\b"),
        ("bathroom", r"\b(salles? de bains?|salle d.eau|sdb|douche|bath ?room|shower)\b"), ("living", r"\b(salon|sejour|living)\b"))


def use_of(config: dict) -> str | None:
    """« bedroom », « kitchen », « living »…: as set in the room's page, else read in its name."""
    said = (config.get("room") or {}).get("uses")
    if said:
        return said
    name = unicodedata.normalize("NFKD", str(config.get("name") or "")).encode("ascii", "ignore").decode().lower()
    return next((use for use, words in USES if re.search(words, name)), None)

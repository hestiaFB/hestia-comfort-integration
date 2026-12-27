"""Every sentence the card, the panel and the notifications say, in French and in English at once.

The card shows the language of the person reading it, an entity and a notification the language of Home Assistant: each
text leaves the engine in both (`both`), so that no brick translates a sentence by itself. The figures follow the
language too: « 1 620 ppm » and « 19,4 °C », “1,620 ppm” and “19.4 °C”.
"""
import re

from .i18n import DICTIONARIES, N_

LANGUAGES = ("fr", "en")
_NAME = re.compile(r"\{(\w+)\}")


def shown(value, lang: str) -> str:
    if isinstance(value, dict):
        return value[lang]
    if isinstance(value, float):
        text = f"{value:.1f}".removesuffix(".0")
        return text.replace(".", ",") if lang == "fr" else text
    if isinstance(value, int):
        return f"{value:,}".replace(",", "\u202f") if lang == "fr" else f"{value:,}"
    return str(value)


def both(french: str, **values) -> dict:
    """A sentence in every language, its {names} filled."""
    texts = {"fr": french, **{k: DICTIONARIES[k].get(french, french) for k in LANGUAGES if k != "fr"}}
    return {k: _NAME.sub(lambda m: shown(values[m.group(1)], k), text) for k, text in texts.items()}


def ppm(value: float) -> int:
    """A CO₂ as said: to the nearest ten."""
    return int(round(value / 10) * 10)


def upper(text: dict) -> dict:
    return {k: v[:1].upper() + v[1:] for k, v in text.items()}


# Each level in a word, as shown on the card.
LEVEL_WORDS = (N_("confortable"), N_("acceptable"), N_("inconfortable"), N_("très inconfortable"))
# What makes a room less comfortable, by level: said after the word (« acceptable, un peu frais »).
CAUSES = {"cold": (N_("un peu frais"), N_("froid"), N_("très froid")), "hot": (N_("un peu chaud"), N_("chaud"), N_("très chaud")),
          "co2": (N_("air un peu chargé"), N_("air chargé"), N_("air très chargé")),
          "pm25": (N_("un peu de fumée"), N_("fumée"), N_("beaucoup de fumée")), "voc": (N_("odeurs"),) * 3,
          "humid": (N_("air très humide"),) * 3, "dry": (N_("air très sec"),) * 3}


def state(level: dict) -> dict:
    """A room's state in one phrase: « confortable », « acceptable, un peu frais », « inconfortable, froid (personne) »."""
    if level["level"] is None:
        return both(N_("non chauffé, sans niveau")) if level["why"] == "unheated" else both(N_("mesures en attente"))
    word = both(LEVEL_WORDS[level["level"]])
    if level["cause"]:
        cause = both(CAUSES[level["cause"]][level["level"] - 1])
        nobody = both(N_("personne")) if level.get("nobody") else None
        return {k: f"{word[k]}, {cause[k]}" + (f" ({nobody[k]})" if nobody else "") for k in LANGUAGES}
    if "air" in level["unmeasured"]:
        return both(N_("confortable, air non mesuré"))
    return word


def measure(level: dict) -> dict | None:
    """The measure that goes with the state: the one that makes it, else the temperature."""
    parts = level["parts"]
    key = level["cause"] if level["cause"] in parts else "humidity" if level["cause"] in ("humid", "dry") else "temperature"
    if key not in parts:
        key = next(iter(parts), None)
    if key is None:
        return None
    value = parts[key]["value"]
    return (both("{v} °C", v=float(round(value, 1))) if key == "temperature" else both("{v} ppm", v=ppm(value)) if key == "co2"
            else both(N_("{v} %"), v=round(value)) if key == "humidity"
            else both("{v} µg/m³", v=round(value)) if key == "pm25" else both(N_("plus que d’habitude")))


# The part of a night, from the longest: (share, words).
SHARES = ((0.9, N_("toute la nuit")), (0.7, N_("les trois quarts de la nuit")), (0.58, N_("les deux tiers de la nuit")),
          (0.42, N_("la moitié de la nuit")), (0.29, N_("un tiers de la nuit")), (0.18, N_("un quart de la nuit")), (0, N_("une partie de la nuit")))
NIGHT_CAUSES = {"cold": (N_("Un peu frais {part}"), N_("Trop froid {part}")), "hot": (N_("Un peu chaud {part}"), N_("Trop chaud {part}")),
                "co2": (N_("Air un peu chargé {part}"), N_("Air renfermé {part}")), "pm25": (N_("Un peu de fumée {part}"), N_("De la fumée {part}")),
                "voc": (N_("Des odeurs {part}"), N_("Des odeurs {part}")),
                "humid": (N_("Air très humide {part}"),) * 2, "dry": (N_("Air très sec {part}"),) * 2}


def night(record: dict) -> tuple[dict, dict | None]:
    """A night's cause in one sentence, and what was fine beside it."""
    warm = record.get("temperature")
    fine = both(N_("La température était bonne, {t} °C."), t=float(warm)) if warm is not None else None
    if record["cause"] is None:
        if "air" in record["unmeasured"]:
            return both(N_("Bonne température")), both(N_("{t} °C en moyenne. L’air n’est pas mesuré."), t=float(warm)) if warm is not None else None
        if warm is None:
            return both(N_("Air frais toute la nuit")), None
        return both(N_("Air frais, bonne température")), both(N_("{t} °C en moyenne."), t=float(warm))
    part = both(next(words for share, words in SHARES if record["share"] >= share))
    main = both(NIGHT_CAUSES[record["cause"]][1 if record["strong"] else 0], part=part)
    if record["cause"] in ("cold", "hot"):
        return main, both(N_("{t} °C en moyenne."), t=float(warm))
    if record["temperature_level"]:
        fine = both(N_("Il faisait {t} °C en moyenne."), t=float(warm)) if warm is not None else None
    return main, fine


MOMENTS = {"night": N_("la nuit"), "morning": N_("le matin"), "afternoon": N_("l’après-midi"), "evening": N_("le soir")}
WEEK_CAUSES = {"cold": N_("le froid"), "hot": N_("la chaleur"), "co2": N_("l’air chargé"), "pm25": N_("la fumée"), "voc": N_("les odeurs"), "humid": N_("l’humidité"), "dry": N_("l’air sec")}
WEEKS = {"A": N_("Très bien"), "B": N_("Bien, dans l’ensemble"), "C": N_("Moyen"), "D": N_("Souvent inconfortable"), "E": N_("Presque toujours inconfortable")}


def week(note: dict) -> tuple[dict, dict | None]:
    """A week's note in words: how it went, and its weak point (« l’air chargé dans Salon, le soir »)."""
    weak = note.get("weak")
    if not weak:
        return both(WEEKS[note["letter"]]), None
    values = {"what": both(WEEK_CAUSES[weak["cause"]]), "when": both(MOMENTS[weak["moment"]])}
    line = (both(N_("Le point faible : {what}, {room}, {when}."), room=weak["room"], **values) if weak.get("room")
            else both(N_("Le point faible : {what}, {when}."), **values))
    return both(WEEKS[note["letter"]]), line

"""Whether someone is at home, and what the alarm says.

The alarm (Alarmo, the home's only panel, or the one the person chooses) says more than the phones:
- armed « away » or « vacation »: nobody is at home;
- armed « night »: people are at home, asleep;
- disarmed, or armed in part: someone is there, unless every phone left (an alarm forgotten).
The weekday hours of « Souvent vide » (household.empty_day) speak only when none of them does (issue 118).
"""

AWAY = ("armed_away", "armed_vacation")
NIGHT = ("armed_night",)
ARMED = ("armed_away", "armed_vacation", "armed_night", "armed_home", "armed_custom_bypass", "arming", "pending", "triggered")
PLATFORM = "alarmo"
NAME = "Alarmo"


def alarm(state):
    """What the alarm says: {"state", "armed", "away", "night"}; None without an alarm."""
    if state in (None, "unknown", "unavailable"):
        return None
    return {"state": state, "armed": state in ARMED, "away": state in AWAY, "night": state in NIGHT}


def occupied(panel, someone=None):
    """True when someone is at home, False when not, None when nothing says it. `someone`: what the people of Home
    Assistant say, None when they say nothing."""
    if panel and panel["away"]:
        return False
    if someone is not None:
        return someone
    return True if panel else None


def pick(panels):
    """The alarm read when none was chosen, among (entity_id, platform): Alarmo, else the home's only one. With several,
    nothing says which one is the house (Aegis makes one more for each group): the person chooses."""
    own = next((entity_id for entity_id, platform in panels if platform == PLATFORM), None)
    return own or (panels[0][0] if len(panels) == 1 else None)

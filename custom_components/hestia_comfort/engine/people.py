"""Whether someone is at home, and what the alarm says.

The alarm (Alarmo, recognised by itself, or any panel the person chooses) says more than the phones:
- armed « away » or « vacation »: nobody is at home;
- armed « night »: people are at home, asleep.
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


def occupied(panel, zone_count=None):
    """True when someone is at home, False when not, None when nothing says it."""
    if panel and panel["away"]:
        return False
    if zone_count is not None:
        return zone_count > 0
    return True if panel else None

"""Whether someone is at home, and what the alarm says.

The alarm (Alarmo or Aegis for Ajax, found by themselves) says more than the phones:
- armed « away » or « vacation »: nobody is at home;
- armed « night »: people are at home, asleep;
- disarmed, or armed in part: someone is there, unless every phone left (an alarm forgotten).
The weekday hours of a home « vide en journée » (household.empty_day) speak only when none of them does (issue 118).
"""

AWAY = ("armed_away", "armed_vacation")
NIGHT = ("armed_night",)
ARMED = ("armed_away", "armed_vacation", "armed_night", "armed_home", "armed_custom_bypass", "arming", "pending", "triggered")
ALARMO, AEGIS = "alarmo", "aegis_ajax"
# The alarms Confort reads by itself, each an extension with its switch (health.py), the first one first.
ALARMS = {ALARMO: "Alarmo", AEGIS: "Aegis for Ajax"}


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


def pick(panels, off=()):
    """The alarm read, among (entity_id, platform, unique_id): the first integration Confort knows that is not turned off.
    Aegis makes one more panel for each group: a group armed does not say that the home is empty, only the whole one is read."""
    return next((entity_id for platform in ALARMS if platform not in off for entity_id, of, unique_id in panels
                 if of == platform and "_group_" not in str(unique_id)), None)

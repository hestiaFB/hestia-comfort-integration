"""The rain and the wind as an open window meets them."""
RAIN = 0.2              # mm/h: it rains
DRIVEN = 25.0           # km/h: from there, the rain is pushed under an overhang
WINDWARD = 60           # degrees: a wind from within this of the side an opening faces blows into it
GUSTS = 45.0            # km/h: doors slam, papers fly
STORM = 60.0            # km/h: worth a notification
# Once measured, the rain is held this long after its last drop: a drizzle that comes and goes switched the advice on and
# off six times in three hours (12 November).
RAIN_KEPT = 30          # minutes
# The gusts too: around a limit, they come and go every minute or two.
WIND_KEPT = 30          # minutes


def rained_on(sheltered: bool, facing: float | None, gust: float | None, wind_from: float | None) -> bool:
    """Whether the rain reaches an opening: one not sheltered, or sheltered but facing a wind that pushes the rain in. The
    side it faces or the wind's not known, gusts strong enough are taken as pushing it in."""
    if not sheltered:
        return True
    if gust is None or gust < DRIVEN:
        return False
    if facing is None or wind_from is None:
        return True
    return abs((wind_from - facing + 540) % 360 - 180) < WINDWARD

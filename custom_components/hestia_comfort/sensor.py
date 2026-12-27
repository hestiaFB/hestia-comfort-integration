"""What the card says, as states for automations; rich observations stay out of Recorder."""
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription
from homeassistant.helpers.entity import EntityCategory

from .engine.level import LEVELS
from .engine.settings import HUMIDITY
from .engine.verdict import ACTING as GESTURES_ACTING, REASONS, STATES, strongest
from .entities import HOME_SENSORS, HomeEntity, VerdictEntity, room_keys

DESCRIPTIONS = {d.key: d for d in (
    # The banner's title, word for word (« Aérez »); its gesture, stable, is an attribute.
    SensorEntityDescription(key="advice", translation_key="advice", icon="mdi:hand-wave-outline"),
    SensorEntityDescription(key="state", translation_key="state", device_class=SensorDeviceClass.ENUM, options=list(STATES)),
    # The card's colour, for a light: hex as state, rgb_color and a saturated hs_color as attributes.
    SensorEntityDescription(key="colour", translation_key="colour", icon="mdi:palette-outline"),
    # How comfortable the room is now: the worst of its temperature and its air (engine/level.py).
    SensorEntityDescription(key="level", translation_key="level", device_class=SensorDeviceClass.ENUM, options=list(LEVELS),
                            icon="mdi:sofa-outline"),
    # The last night's note, A to E.
    SensorEntityDescription(key="night", translation_key="night", device_class=SensorDeviceClass.ENUM, options=list("ABCDE"),
                            icon="mdi:weather-night"),
    SensorEntityDescription(key="humidity", translation_key="humidity", device_class=SensorDeviceClass.ENUM, options=list(HUMIDITY),
                            icon="mdi:water-percent"),
    SensorEntityDescription(key="heating_action", translation_key="heating_action", device_class=SensorDeviceClass.ENUM,
                            options=["heating", "idle", "off", "cooling", "unknown", "not_configured"]),
    # Why, in the engine's terms: for diagnosis, the card's words are in « Conseil ».
    SensorEntityDescription(key="reason", translation_key="reason", entity_category=EntityCategory.DIAGNOSTIC,
                            device_class=SensorDeviceClass.ENUM, options=list(REASONS), entity_registry_enabled_default=False),
    SensorEntityDescription(key="coverage", translation_key="coverage", entity_category=EntityCategory.DIAGNOSTIC,
                            device_class=SensorDeviceClass.ENUM, options=["partial", "configured_sources_available"]),
)}
HOME_DESCRIPTIONS = {
    "rooms_asking": SensorEntityDescription(key="rooms_asking", icon="mdi:home-alert-outline"),
    "advice": SensorEntityDescription(key="advice", icon="mdi:hand-wave-outline"),
    "colour": SensorEntityDescription(key="colour", icon="mdi:palette-outline"),
}


def colour_attributes(verdict):
    return {"rgb_color": verdict["rgb"], "hs_color": [verdict["hue"], 100] if verdict["hue"] is not None else None,
            "niveau": verdict["mood"]}


async def async_setup_entry(hass, entry, async_add_entities):
    if entry.data.get("home"):
        async_add_entities(HomeSensor(entry, HOME_DESCRIPTIONS[k]) for k in HOME_SENSORS)
        return
    coordinator = entry.runtime_data
    async_add_entities(ComfortSensor(coordinator, entry, key) for key in room_keys(coordinator)["sensor"])


class ComfortSensor(VerdictEntity, SensorEntity):
    def __init__(self, coordinator, entry, key):
        super().__init__(coordinator, entry, key)
        self.entity_description = DESCRIPTIONS[self.name_key]

    @property
    def native_value(self):
        data, key = self.coordinator.data, self.name_key
        if key == "coverage":
            return "partial" if data["missing"] else "configured_sources_available"
        if key == "reason":
            return data["advice"]["subject"]
        if key == "level":
            level = data["level"]["level"]
            return LEVELS[level] if level is not None else None
        if key == "night":
            return (data["night"] or {}).get("letter")
        if key == "heating_action":
            return self._heating()[0]
        verdict = self.verdict() if self.shared else data["verdict"]
        return {"advice": verdict["title"], "state": verdict["state"], "colour": verdict["colour"], "humidity": verdict["humidity"]}[key]

    def _heating(self):
        """The heating as its thermostat says it, and where that comes from."""
        if not self.coordinator.sources.get("heating"):
            return "not_configured", None
        seen = self.coordinator.data["observations"].get("heating") or {}
        value = seen.get("value") if seen.get("quality") == "valid" else None
        return value if value in ("heating", "idle", "off", "cooling") else "unknown", seen.get("detail")

    @property
    def extra_state_attributes(self):
        data, key = self.coordinator.data, self.name_key
        if key == "heating_action":
            detail = self._heating()[1]
            indicator = self.coordinator.sources.get("heating_indicator")
            return {"source": {"indicator": "indicateur", "hvac_action": "hvac_action", "hvac_mode": "mode"}.get(detail),
                    **({"indicateur": indicator} if indicator else {})}
        if key == "reason":
            return {"missing": data["missing"]}
        if key == "level":
            level = data["level"]
            return {"cause": level["cause"], "mesures": {k: p["value"] for k, p in level["parts"].items()}, "non_mesure": level["unmeasured"],
                    "indicateurs": [m["text"][self.coordinator.home.language] for m in level["marks"]]}
        if key == "night":
            return {k: data["night"][k] for k in ("day", "temperature", "co2", "humidity")} if data["night"] else None
        if key not in ("advice", "colour"):
            return None
        verdict = self.verdict() if self.shared else data["verdict"]
        if key == "colour":
            return colour_attributes(verdict)
        return {"geste": verdict["gesture"], "precision": verdict["line"], "raison": verdict["reason"], "pastille": verdict["pill"]}


class HomeSensor(HomeEntity, SensorEntity):
    def __init__(self, entry, description):
        super().__init__(entry, description.key)
        self.entity_description = description
        self._attr_translation_key = f"home_{description.key}"

    def _first(self):
        found = self.units()
        best = strongest([v for _, v in found])
        return next(((name, v) for name, v in found if v is best), (None, None))

    @property
    def native_value(self):
        found = self.units()
        if self.key == "rooms_asking":
            return sum(1 for _, v in found if v["gesture"] in GESTURES_ACTING)
        name, verdict = self._first()
        if verdict is None:
            return None
        if self.key == "colour":
            return verdict["colour"]
        return f"{name} : {verdict['title']}" if verdict["gesture"] in GESTURES_ACTING else "Rien à faire"

    @property
    def extra_state_attributes(self):
        name, verdict = self._first()
        if verdict is None:
            return None
        if self.key == "colour":
            return colour_attributes(verdict)
        if self.key == "rooms_asking":
            return {"pieces": [n for n, v in self.units() if v["gesture"] in GESTURES_ACTING]}
        return {"piece": name, "geste": verdict["gesture"], "pastille": verdict["pill"]}

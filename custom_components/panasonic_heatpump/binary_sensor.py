"""GoHeishaMon status signals."""
from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity

from .const import DOMAIN, EXT
from .telemetry import Reading


class Status(Reading, BinarySensorEntity):
    @property
    def is_on(self):
        return self._value


async def async_setup_entry(hass, entry, async_add_entities):
    if not entry.options.get(EXT, False):
        return
    data = hass.data[DOMAIN][entry.entry_id]
    online = Status(data, "telemetry_online", (), data["hub"].online)
    online._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    states = [online]
    for topic in ("Defrosting_State", "Internal_Heater_State", "External_Heater_State",
                  "Force_Heater_State", "Sterilization_State", "Main_Schedule_State"):
        states.append(Status(data, topic.lower(), (topic,), {"0": False, "1": True}.get))
    async_add_entities(states)

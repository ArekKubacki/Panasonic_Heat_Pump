import logging
from homeassistant.components.number import NumberEntity
from homeassistant.components.mqtt import async_publish, async_subscribe
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class PanasonicHeatPumpTemp(NumberEntity, RestoreEntity):
    """Representation of a Panasonic Heat Pump Temperature Number entity."""

    _attr_should_poll = False

    def __init__(self, hass, device_name, label, command_topic, state_topic, unique_suffix):
        self.hass = hass
        self._device_name = device_name
        self._label = label
        self._command_topic = command_topic
        self._state_topic = state_topic
        self._attr_native_value = None
        self._remove_listener = None

        self._attr_unique_id = f"{device_name.lower().replace(' ', '_')}_{unique_suffix}"
        self._attr_name = f"{device_name} {label}"
        self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
        self._attr_suggested_display_precision = 0

        # Set static min/max values and icon based on label
        if label == "heat_temp":
            self._attr_native_min_value = -5.0
            self._attr_native_max_value = 5.0
            self._attr_native_step = 1.0
            self._attr_icon = "mdi:thermometer"
        elif label == "cool_temp":
            self._attr_native_min_value = 18.0
            self._attr_native_max_value = 20.0
            self._attr_native_step = 1.0
            self._attr_icon = "mdi:snowflake"
        elif label == "dhw_temp":
            self._attr_native_min_value = 40.0
            self._attr_native_max_value = 60.0
            self._attr_native_step = 1.0
            self._attr_icon = "mdi:water-pump"
        elif label == "heatingOutdoor_temp":
            self._attr_native_min_value = 5.0
            self._attr_native_max_value = 35.0
            self._attr_native_step = 1.0
            self._attr_icon = "mdi:home-thermometer-outline"
        else:
            self._attr_native_min_value = 5.0
            self._attr_native_max_value = 35.0
            self._attr_native_step = 1.0
            self._attr_icon = "mdi:thermometer"

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._device_name)},
            name=self._device_name,
            manufacturer="Panasonic",
            model="Heat Pump",
        )

    async def async_set_native_value(self, value: float) -> None:
        """Publish a new value to the device via MQTT."""
        if not (self._attr_native_min_value <= value <= self._attr_native_max_value and float(value).is_integer()):
            raise ValueError("Invalid temperature or step")
        await async_publish(
            self.hass,
            topic=self._command_topic,
            payload=str(int(value)),
            qos=0,
            retain=False
        )


    async def async_added_to_hass(self):
        """Restore previous state and subscribe to MQTT topic."""
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and last_state.state not in (None, ""):
            try:
                self._attr_native_value = float(last_state.state)
                _LOGGER.debug(f"Restored previous value for {self.name}: {self._attr_native_value}")
            except ValueError:
                _LOGGER.warning(f"Could not restore invalid state: {last_state.state}")

        async def message_received(msg):
            try:
                self._attr_native_value = round(float(msg.payload))
                self.async_write_ha_state()
                _LOGGER.debug(f"Updated {self.name} from MQTT topic {self._state_topic}: {self._attr_native_value}")
            except ValueError:
                _LOGGER.warning(f"Received invalid payload for {self.name}: {msg.payload}")

        self._remove_listener = await async_subscribe(
            self.hass, self._state_topic, message_received, qos=0
        )

    async def async_will_remove_from_hass(self):
        """Unsubscribe when entity is removed."""
        if self._remove_listener is not None:
            self._remove_listener()
            self._remove_listener = None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback
) -> None:
    """Set up Panasonic Heat Pump Number entities from config entry."""
    device_name = hass.data[DOMAIN][entry.entry_id]["name"]

    entities = [
        PanasonicHeatPumpTemp(
            hass, device_name,
            "heat_temp",
            "panasonic_heat_pump/SetZ1HeatRequestTemperature",
            "panasonic_heat_pump/sdc/Z1_Heat_Request_Temp",
            "z1_heat"
        ),
        PanasonicHeatPumpTemp(
            hass, device_name,
            "cool_temp",
            "panasonic_heat_pump/SetZ1CoolRequestTemperature",
            "panasonic_heat_pump/sdc/Z1_Cool_Request_Temp",
            "z1_cool"
        ),
        PanasonicHeatPumpTemp(
            hass, device_name,
            "dhw_temp",
            "panasonic_heat_pump/SetDHWTemp",
            "panasonic_heat_pump/sdc/DHW_Target_Temp",
            "dhw"
        ),
        PanasonicHeatPumpTemp(
            hass, device_name,
            "heatingOutdoor_temp",
            "panasonic_heat_pump/SetHeatingOffOutdoorTemp",
            "panasonic_heat_pump/sdc/Heating_Off_Outdoor_Temp",
            "heatingOutdoor_temp"
        ),
    ]

    async_add_entities(entities)

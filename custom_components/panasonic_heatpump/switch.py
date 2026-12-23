import logging
from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.components.mqtt import async_publish, async_subscribe

from .const import DOMAIN, EXT

_LOGGER = logging.getLogger(__name__)

SWITCH_TOPICS = {
    "holiday_mode": {
        "command_topic": "panasonic_heat_pump/SetHolidayMode",
        "state_topic": "panasonic_heat_pump/sdc/Holiday_Mode_State",
        "on_states": [1, 2],  # Scheduled or Active
    },
    "force_dhw": {
        "command_topic": "panasonic_heat_pump/SetForceDHW",
        "state_topic": "panasonic_heat_pump/sdc/Force_DHW_State",
        "on_states": [1],
    },
    "force_defrost": {
        "command_topic": "panasonic_heat_pump/SetForceDefrost",
        "state_topic": "panasonic_heat_pump/sdc/Defrosting_State",
        "on_states": [1],
    },
    "force_sterilization": {
        "command_topic": "panasonic_heat_pump/SetForceSterilization",
        "state_topic": "panasonic_heat_pump/sdc/Sterilization_State",
        "on_states": [1],
    },
    "pump": {
        "command_topic": "panasonic_heat_pump/SetPump",
        "state_topic": "panasonic_heat_pump/sdc/Z1_Pump_State",
        "on_states": [1],
    },
}

class PanasonicHeatPumpSwitch(SwitchEntity):
    """Representation of a Panasonic Heat Pump Switch entity with MQTT state feedback."""

    _attr_should_poll = False

    def __init__(self, hass: HomeAssistant, name: str, translation_key: str, config: dict):
        self.hass = hass
        self._name = name
        self._translation_key = translation_key
        self._command_topic = config["command_topic"]
        self._state_topic = config["state_topic"]
        self._on_states = config["on_states"]
        self._attr_name = f"{name} {translation_key}"
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{name.lower().replace(' ', '_')}_{translation_key}"
        self._attr_is_on = None
        self._unsub_state = None

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._name)},
            name=self._name,
            manufacturer="Panasonic",
            model="Heat Pump",
        )

    async def async_turn_on(self, **kwargs) -> None:
        """Turn the switch on."""
        await async_publish(
            self.hass,
            topic=self._command_topic,
            payload="1",
            qos=0,
            retain=False
        )
        _LOGGER.debug(f"Sent ON command to {self._command_topic}")

    async def async_turn_off(self, **kwargs) -> None:
        """Turn the switch off."""
        await async_publish(
            self.hass,
            topic=self._command_topic,
            payload="0",
            qos=0,
            retain=False
        )
        _LOGGER.debug(f"Sent OFF command to {self._command_topic}")

    async def async_added_to_hass(self) -> None:
        """Subscribe to MQTT topic on entity addition."""
        @callback
        def message_received(msg):
            try:
                payload = int(msg.payload)
                self._attr_is_on = None if payload < 0 else payload in self._on_states
                _LOGGER.debug(f"Received MQTT update {msg.payload} on {self._state_topic}, is_on={self._attr_is_on}")
                self.async_write_ha_state()
            except ValueError:
                _LOGGER.warning(f"Invalid payload {msg.payload} on topic {self._state_topic}")

        self._unsub_state = await async_subscribe(
            self.hass, self._state_topic, message_received, qos=0
        )
        _LOGGER.debug(f"Subscribed to {self._state_topic} for {self._attr_name}")

    async def async_will_remove_from_hass(self) -> None:
        """Unsubscribe from MQTT topic when entity is removed."""
        if self._unsub_state is not None:
            self._unsub_state()
            _LOGGER.debug(f"Unsubscribed from {self._state_topic} for {self._attr_name}")

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback
) -> None:
    """Set up Panasonic Heat Pump Switch entities from config entry."""
    name = hass.data[DOMAIN][entry.entry_id]["name"]

    entities = [
        PanasonicHeatPumpSwitch(hass, name, key, config)
        for key, config in SWITCH_TOPICS.items()
    ]

    if entry.options.get(EXT, False):
        entities.append(PanasonicHeatPumpSwitch(hass, name, "heatpump_state", {
            "command_topic": "panasonic_heat_pump/SetHeatpump",
            "state_topic": "panasonic_heat_pump/sdc/Heatpump_State",
            "on_states": [1],
        }))
    async_add_entities(entities)

import logging
from homeassistant.components.select import SelectEntity
from homeassistant.components.mqtt import async_publish, async_subscribe
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback

from .const import DOMAIN, EXT, AUTO, MODES

_LOGGER = logging.getLogger(__name__)

QUIET_MODE_OPTIONS = [
    ("off", 0),
    ("less_power", 1),
    ("even_less_power", 2),
    ("least_power", 3),
]

POWERFUL_MODE_OPTIONS = [
    ("off", 0),
    ("30_minutes", 1),
    ("60_minutes", 2),
    ("90_minutes", 3),
]

class PanasonicHeatPumpSelect(SelectEntity, RestoreEntity):
    """Representation of a Panasonic Heat Pump Select entity."""

    _attr_should_poll = False

    def __init__(self, hass, name, translation_key, set_topic, get_topic, options):
        self.hass = hass
        self._name = name
        self._set_topic = set_topic
        self._get_topic = get_topic
        self._options = options
        self._attr_name = f"{name} {translation_key}"
        self._attr_options = [option[0] for option in options]
        self._attr_current_option = None
        self._attr_translation_key = translation_key
        self._attr_unique_id = f"{name.lower().replace(' ', '_')}_{translation_key}"
        self._unsub_state = None
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._name)},
            name=self._name,
            manufacturer="Panasonic",
            model="Heat Pump",
        )

    async def async_select_option(self, option: str) -> None:
        """Handle selecting an option."""
        for opt, value in self._options:
            if opt == option:
                await async_publish(
                    self.hass,
                    topic=self._set_topic,
                    payload=str(value),
                    qos=0,
                    retain=False
                )
                _LOGGER.debug(f"Publishing {self._name}: {option} -> {value}")
                return
        _LOGGER.warning(f"Invalid option selected: {option}")

    async def async_added_to_hass(self) -> None:
        """Subscribe to the MQTT topic and restore last known state."""
        await super().async_added_to_hass()

        if self._attr_translation_key != "operating_mode":
            last_state = await self.async_get_last_state()
            if last_state and last_state.state in self._attr_options:
                self._attr_current_option = last_state.state

        @callback
        def message_received(msg):
            """Handle new MQTT messages."""
            try:
                value = int(msg.payload)
                if self._attr_translation_key == "operating_mode":
                    value = AUTO.get(value, value)
                    if value not in range(len(MODES)):
                        self._attr_current_option = None
                        self.async_write_ha_state()
                        return
                for opt, val in self._options:
                    if val == value:
                        self._attr_current_option = opt
                        self.async_write_ha_state()
                        _LOGGER.debug(f"Received {self._name} update: {opt} ({value})")
                        return
                _LOGGER.warning(f"Unknown value received for {self._name}: {value}")
            except ValueError:
                _LOGGER.error(f"Invalid payload for {self._name}: {msg.payload}")

        self._unsub_state = await async_subscribe(
            self.hass, self._get_topic, message_received, qos=0
        )

    async def async_will_remove_from_hass(self) -> None:
        """Unsubscribe when entity is removed."""
        if self._unsub_state is not None:
            self._unsub_state()

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback
) -> None:
    """Set up Panasonic Heat Pump Select entities from config entry."""
    name = hass.data[DOMAIN][entry.entry_id]["name"]

    entities = [
        PanasonicHeatPumpSelect(
            hass, name, "quiet_mode",
            "panasonic_heat_pump/SetQuietMode",
            "panasonic_heat_pump/sdc/Quiet_Mode_Level",
            QUIET_MODE_OPTIONS
        ),
        PanasonicHeatPumpSelect(
            hass, name, "powerful_mode",
            "panasonic_heat_pump/SetPowerfulMode",
            "panasonic_heat_pump/sdc/Powerful_Mode_Time",
            POWERFUL_MODE_OPTIONS
        ),
    ]

    if entry.options.get(EXT, False):
        entities.append(PanasonicHeatPumpSelect(
            hass, name, "operating_mode", "panasonic_heat_pump/SetOperationMode",
            "panasonic_heat_pump/sdc/Operating_Mode_State",
            [(mode, code) for code, mode in enumerate(MODES)],
        ))
    async_add_entities(entities)

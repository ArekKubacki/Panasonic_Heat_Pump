import logging
from homeassistant.components.mqtt import async_publish, async_subscribe
from homeassistant.components.climate import ClimateEntity
from homeassistant.components.climate.const import HVACMode, ClimateEntityFeature
from homeassistant.const import UnitOfTemperature
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

PLATFORM = "climate"

class PanasonicHeatPumpClimate(ClimateEntity):
    """Representation of the Panasonic Heat Pump Climate device."""

    _attr_should_poll = False

    _attr_translation_key = "panasonic_heatpump"
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT_COOL]
    _attr_supported_features = ClimateEntityFeature.PRESET_MODE

    def __init__(self, hass: HomeAssistant, name: str):
        self.hass = hass
        self._hvac_mode = HVACMode.OFF
        self._name = name
        self._current_temperature = None
        self._target_temperature = None
        self._attr_preset_modes = [
            "heat", "cool", "auto", "water", "heat_water", "cool_water", "auto_water"
        ]
        self._attr_preset_mode = None
        self._attr_unique_id = f"{name.lower().replace(' ', '_')}_climate"

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self._name)},
            name=self._name,
            manufacturer="Panasonic",
            model="Heat Pump",
        )

    @property
    def name(self):
        return self._name

    @property
    def hvac_mode(self):
        return self._hvac_mode

    @property
    def current_temperature(self):
        return self._current_temperature

    @property
    def target_temperature(self):
        return self._target_temperature

    @property
    def icon(self):
        icons = {
            "heat": "mdi:fire",
            "cool": "mdi:snowflake-variant",
            "water": "mdi:water",
            "heat_water": "mdi:heat-pump-outline",
            "cool_water": "mdi:sun-snowflake",
            "auto": "mdi:arrow-decision-auto-outline",
            "auto_water": "mdi:sun-snowflake-variant",
            "defrost": "mdi:snowflake-alert",
            "defrost_water": "mdi:snowflake-alert",
        }
        return icons.get(self._attr_preset_mode, "mdi:home-thermometer")

    async def async_set_hvac_mode(self, hvac_mode):
        payload = "0" if hvac_mode == HVACMode.OFF else "1"
        await async_publish(self.hass, "panasonic_heat_pump/SetHeatpump", payload)
        self._hvac_mode = hvac_mode
        self.async_write_ha_state()

    @property
    def preset_mode(self) -> str | None:
        return self._attr_preset_mode

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set new preset mode."""
        preset_to_code = {
            "heat": "0",
            "cool": "1",
            "auto": "2",
            "water": "3",
            "heat_water": "4",
            "cool_water": "5",
            "auto_water": "6",
        }
        mode_code = preset_to_code.get(preset_mode)
        if mode_code is None:
            _LOGGER.error(f"Unknown preset mode selected: {preset_mode}")
            return

        await async_publish(
            self.hass,
            topic="panasonic_heat_pump/SetOperationMode",
            payload=mode_code,
            qos=0,
            retain=False,
        )

        self._attr_preset_mode = preset_mode
        self.async_write_ha_state()

    async def async_added_to_hass(self):
        async def message_received(msg):
            payload = msg.payload
            topic = msg.topic

            if topic.endswith("Heatpump_State"):
                self._hvac_mode = HVACMode.HEAT_COOL if payload == "1" else HVACMode.OFF
            elif topic.endswith("Main_Outlet_Temp"):
                try:
                    self._current_temperature = float(payload)
                except ValueError:
                    pass
            elif topic.endswith("Main_Target_Temp"):
                try:
                    self._target_temperature = float(payload)
                except ValueError:
                    pass
            elif topic.endswith("Operating_Mode_State"):
                code_to_preset = {
                    "0": "heat",
                    "1": "cool",
                    "2": "auto",
                    "3": "water",
                    "4": "heat_water",
                    "5": "cool_water",
                    "6": "auto_water",
                    "7": "auto", "8": "auto_water", "9": "auto", "10": "auto_water",
                }
                self._attr_preset_mode = code_to_preset.get(payload)

            self.async_write_ha_state()

        self.async_on_remove(await async_subscribe(self.hass, "panasonic_heat_pump/sdc/Heatpump_State", message_received))
        self.async_on_remove(await async_subscribe(self.hass, "panasonic_heat_pump/sdc/Main_Outlet_Temp", message_received))
        self.async_on_remove(await async_subscribe(self.hass, "panasonic_heat_pump/sdc/Main_Target_Temp", message_received))
        self.async_on_remove(await async_subscribe(self.hass, "panasonic_heat_pump/sdc/Operating_Mode_State", message_received))


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback
) -> None:
    """Set up Panasonic Heat Pump Climate from config entry."""
    name = hass.data[DOMAIN][entry.entry_id]["name"]
    entity = PanasonicHeatPumpClimate(hass, name)
    async_add_entities([entity])

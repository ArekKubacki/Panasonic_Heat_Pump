"""Panasonic Heat Pump integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN, EXT
from .telemetry import Telemetry

PLATFORMS = ["binary_sensor", "climate", "number", "sensor", "select", "switch"]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Panasonic Heat Pump from a config entry."""
    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = {
        "name": entry.data["name"],
    }

    hub = Telemetry(entry.options.get(EXT, False))
    hass.data[DOMAIN][entry.entry_id]["hub"] = hub
    await hub.start(hass, entry)
    entry.async_on_unload(entry.add_update_listener(_reload))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload Panasonic Heat Pump config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok


async def _reload(hass, entry):
    await hass.config_entries.async_reload(entry.entry_id)

"""One subscription per entry for readouts. No commands or retained writes."""
from datetime import timedelta
from math import isfinite
from time import monotonic

from homeassistant.components.mqtt import async_subscribe
from homeassistant.core import callback
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval

from .const import BASE, DOMAIN

TTL = 900


def numeric(raw):
    try:
        value = float(raw)
    except (ValueError, TypeError):
        return None
    return value if isfinite(value) else None


class Telemetry:
    def __init__(self, extended=False):
        self.extended = extended
        self.listeners = set()
        self.samples = {}
        self.last = None

    async def start(self, hass, entry):
        entry.async_on_unload(await async_subscribe(hass, BASE + "+", self.receive, qos=0))
        entry.async_on_unload(async_track_time_interval(hass, self.expire, timedelta(seconds=30)))

    @callback
    def receive(self, msg):
        topic = msg.topic[len(BASE):]
        if self.extended and getattr(msg, "retain", False):
            return
        self.last = monotonic()
        self.samples[topic] = (self.last, msg.payload.strip())
        for entity in tuple(self.listeners):
            if topic in entity.keys or not entity.keys:
                entity.refresh()

    @callback
    def expire(self, now):
        for entity in tuple(self.listeners):
            entity.refresh()

    def get(self, topic, expire=True):
        sample = self.samples.get(topic)
        if sample and (not expire or monotonic() - sample[0] <= TTL):
            return sample[1]
        return None

    def online(self):
        return self.last is not None and monotonic() - self.last <= TTL


class Reading:
    _attr_should_poll = False

    def __init__(self, data, key, keys, convert, enabled=True, expire=True):
        name = data["name"]
        self.hub = data["hub"]
        self.keys = keys
        self.convert = convert
        self.expire = expire
        self._attr_entity_registry_enabled_default = enabled
        self._attr_unique_id = f"{name.lower().replace(' ', '_')}_{key}"
        self._attr_name = f"{name} {key}"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, name)}, name=name,
                                            manufacturer="Panasonic", model="Heat Pump")
        self._value = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.hub.listeners.add(self)
        self.async_on_remove(lambda: self.hub.listeners.discard(self))
        self.refresh(initial=True)

    @callback
    def refresh(self, initial=False):
        values = [self.hub.get(key, self.expire) for key in self.keys]
        result = self.convert(*values) if None not in values else None
        if initial or result != self._value:
            self._value = result
            if not initial:
                self.async_write_ha_state()

"""These flags are settings, not live power or alarm conditions."""

from homeassistant.components.binary_sensor import BinarySensorEntity

from .entity import AquaEntity
from .heater import BINARY


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(HeaterFlag(entry.runtime_data, key) for key in BINARY)


class HeaterFlag(AquaEntity, BinarySensorEntity):
    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self._attr_icon = {
            "heater_enabled": "mdi:water-thermometer",
            "heater_sound": "mdi:volume-high",
            "heater_alarm": "mdi:bell-outline",
        }[key]

    @property
    def is_on(self):
        return self.coordinator.data[self.key]

"""UltraMax BT time entities."""

from homeassistant.components.time import TimeEntity

from .entity import AquaEntity
from .protocol import CLOCKS

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(AquaTime(entry.runtime_data, key) for key in CLOCKS)


class AquaTime(AquaEntity, TimeEntity):
    @property
    def native_value(self):
        return self.setting

    async def async_set_value(self, value):
        await self.coordinator.change(self.key, value)

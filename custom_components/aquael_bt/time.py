"""AquaEL BT time entities."""

from homeassistant.components.time import TimeEntity

from . import is_heater
from .entity import ControlEntity
from .heater_control import TIMES
from .protocol import CLOCKS

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        AquaTime(entry.runtime_data, key)
        for key in (TIMES if is_heater(entry) else CLOCKS)
    )


class AquaTime(ControlEntity, TimeEntity):
    @property
    def native_value(self):
        return self.setting

    async def async_set_value(self, value):
        await self.coordinator.change(self.key, value)

"""AquaEL BT select entities."""

from homeassistant.components.select import SelectEntity

from . import is_heater
from .entity import ControlEntity
from .heater_control import OPTIONS
from .protocol import MODES

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        AquaSelect(entry.runtime_data, key)
        for key in (OPTIONS if is_heater(entry) else MODES)
    )


class AquaSelect(ControlEntity, SelectEntity):
    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self._attr_options = list((OPTIONS if self.heater else MODES)[key])

    @property
    def current_option(self):
        return self.setting

    async def async_select_option(self, value):
        await self.coordinator.change(self.key, value)

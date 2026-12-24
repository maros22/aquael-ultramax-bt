"""AquaEL BT switch entities."""

from homeassistant.components.switch import SwitchEntity

from . import is_heater
from .entity import ControlEntity
from .heater_control import BINARY
from .protocol import SWITCHES

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        AquaSwitch(entry.runtime_data, key)
        for key in (BINARY if is_heater(entry) else SWITCHES)
    )


class AquaSwitch(ControlEntity, SwitchEntity):
    @property
    def is_on(self):
        return self.setting

    async def async_turn_on(self, **kwargs):
        await self.coordinator.change(self.key, True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.change(self.key, False)

"""AquaEL BT number entities."""

from homeassistant.components.number import NumberEntity, NumberMode

from . import is_heater
from .entity import ControlEntity
from .heater_control import NUMBERS
from .protocol import LIMITS

PARALLEL_UPDATES = 0


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        AquaNumber(entry.runtime_data, key)
        for key in (NUMBERS if is_heater(entry) else LIMITS)
    )


class AquaNumber(ControlEntity, NumberEntity):
    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        if self.heater:
            (
                self._attr_native_min_value,
                self._attr_native_max_value,
                self._attr_native_step,
                self._attr_native_unit_of_measurement,
            ) = NUMBERS[key]
            self._attr_mode = NumberMode.BOX
            return
        (
            self._attr_native_min_value,
            self._attr_native_max_value,
            self._attr_native_unit_of_measurement,
        ) = LIMITS[key]
        self._attr_native_step = 0.01 if LIMITS[key][2] == "%" else 1
        self._attr_mode = NumberMode.BOX

    @property
    def native_value(self):
        return self.setting

    async def async_set_native_value(self, value):
        await self.coordinator.change(self.key, value)

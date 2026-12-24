"""Stable device identity and common coordinator-backed state."""

from datetime import time

from homeassistant.const import EntityCategory
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN, is_heater
from .protocol import display


class AquaEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key):
        super().__init__(coordinator)
        self.key = key
        self._attr_translation_key = key
        addr = coordinator.address
        self._attr_unique_id = f"{addr}_{key}"
        heater = is_heater(coordinator.config_entry)
        model = "Flow Heater BT" if heater else "UltraMax BT"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, addr)},
            connections={(CONNECTION_BLUETOOTH, addr)},
            manufacturer="AquaEL",
            model=model if heater else "UltraMax BT 2000",
            name=f"{model} {addr[-5:]}",
        )

    @property
    def setting(self):
        return display(self.key, self.coordinator.data[self.key])


class ControlEntity(AquaEntity):
    """Separate heater controls from their stable read-only sensor IDs."""

    def __init__(self, coordinator, key):
        super().__init__(coordinator, key)
        self.heater = is_heater(coordinator.config_entry)
        if self.heater:
            self._attr_translation_key = "set_" + key
            self._attr_unique_id = f"{coordinator.address}_set_{key}"
            self._attr_entity_category = EntityCategory.CONFIG

    @property
    def available(self):
        return super().available and (
            not self.heater or self.coordinator.data.get(self.key) is not None
        )

    @property
    def setting(self):
        if not self.heater:
            return super().setting
        value = self.coordinator.data[self.key]
        if self.key in ("heater_start", "heater_end") and value is not None:
            return time.fromisoformat(value)
        return value

"""Stable device identity and common coordinator-backed state."""

from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import DOMAIN
from .protocol import display


class AquaEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key):
        super().__init__(coordinator)
        self.key = key
        self._attr_translation_key = key
        addr = coordinator.address
        self._attr_unique_id = f"{addr}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, addr)},
            connections={(CONNECTION_BLUETOOTH, addr)},
            manufacturer="AquaEL",
            model="UltraMax BT 2000",
            name=f"UltraMax BT {addr[-5:]}",
        )

    @property
    def setting(self):
        return display(self.key, self.coordinator.data[self.key])

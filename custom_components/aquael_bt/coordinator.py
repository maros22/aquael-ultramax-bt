"""Route each operation through HA's currently available BLE adapter or proxy."""

import logging
from datetime import timedelta

from bleak import BleakClient
from bleak_retry_connector import establish_connection
from homeassistant.components import bluetooth
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from . import CONTROL, DOMAIN, HEATER_CONTROL, is_heater
from .heater import Heater
from .heater_control import ControlledHeater
from .transport import Filter, InvalidFrame, Offline, Rejected


async def connect(hass, address):
    device = bluetooth.async_ble_device_from_address(hass, address, connectable=True)
    if device is None:
        raise Offline()
    return await establish_connection(BleakClient, device, "AquaEL BT", max_attempts=1)


class AquaCoordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        super().__init__(
            hass,
            logging.getLogger(__name__),
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(minutes=2),
            always_update=False,
        )
        self.address = entry.data["address"]
        self.device = (
            ControlledHeater(
                lambda: connect(hass, self.address),
                lambda: entry.options.get(HEATER_CONTROL) is True,
            )
            if is_heater(entry)
            else Filter(
                lambda: connect(hass, self.address),
                lambda: entry.options.get(CONTROL) is True,
            )
        )

    async def _async_update_data(self):
        try:
            return await self.device.read()
        except InvalidFrame as exc:
            raise UpdateFailed(f"Invalid AquaEL GATT profile or value: {exc}") from exc
        except Offline as exc:
            raise UpdateFailed("AquaEL BLE connection unavailable") from exc

    async def change(self, key, value):
        try:
            if isinstance(self.device, Heater):
                if not self.last_update_success:
                    raise Rejected("heater_invalid")
                state, verified = await self.device.change(key, value, self.data)
            else:
                state, verified = await self.device.change(key, value)
        except Rejected as exc:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key=str(exc)
            ) from exc
        except (InvalidFrame, Offline) as exc:
            self.async_set_update_error(exc)
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="heater_unavailable"
                if isinstance(self.device, Heater)
                else "unavailable",
            ) from exc
        self.async_set_updated_data(state)
        if not verified:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="unverified"
            )

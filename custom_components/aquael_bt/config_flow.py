"""No connection on discovery until the user confirms the address."""

import re

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.device_registry import format_mac

from . import CONTROL, DOMAIN
from .coordinator import connect
from .protocol import SERVICES, InvalidFrame
from .transport import Filter, Offline


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Options()

    async def async_step_bluetooth(self, discovery_info):
        self.address = format_mac(discovery_info.address).upper()
        await self.async_set_unique_id(self.address)
        self._abort_if_unique_id_configured()
        self.context["title_placeholders"] = {"address": self.address}
        return await self.async_step_bluetooth_confirm()

    async def probe(self, address):
        try:
            await Filter(lambda: connect(self.hass, address)).read()
        except InvalidFrame:
            return "incompatible"
        except Offline:
            return "cannot_connect"
        return None

    def finish(self, address):
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=f"UltraMax BT {address[-5:]}", data={"address": address}
        )

    async def async_step_bluetooth_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            if not (error := await self.probe(self.address)):
                return self.finish(self.address)
            errors["base"] = error
        return self.async_show_form(
            step_id="bluetooth_confirm",
            data_schema=vol.Schema({}),
            description_placeholders={"address": self.address},
            errors=errors,
        )

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            raw = user_input["address"].strip()
            if re.fullmatch(r"(?:[a-fA-F0-9]{2}[:-]?){5}[a-fA-F0-9]{2}", raw):
                address = format_mac(raw.replace("-", "").replace(":", "")).upper()
                await self.async_set_unique_id(address, raise_on_progress=False)
                self._abort_if_unique_id_configured()
                if not (error := await self.probe(address)):
                    return self.finish(address)
                errors["base"] = error
            else:
                errors["address"] = "invalid_address"
        candidates = sorted(
            {
                format_mac(info.address).upper()
                for info in bluetooth.async_discovered_service_info(
                    self.hass, connectable=True
                )
                if (info.name or "").upper().startswith("ULTRAMAX BT")
                or set(info.service_uuids or ()).intersection(SERVICES.values())
            }
        )
        field = selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=candidates,
                custom_value=True,
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required("address"): field}),
            errors=errors,
        )


class Options(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONTROL, default=self.config_entry.options.get(CONTROL, False)
                    ): bool
                }
            ),
        )

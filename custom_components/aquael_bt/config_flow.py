"""No connection on discovery until the user confirms the address."""

import re

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.device_registry import format_mac

from . import CONTROL, DOMAIN, HEATER, HEATER_CONTROL, is_heater
from .coordinator import connect
from .heater import ADV_UUID, Probe
from .heater import SERVICES as HEATER_SERVICES
from .protocol import SERVICES, InvalidFrame
from .transport import Offline


def family(info):
    name = (info.name or "").upper()
    services = set(info.service_uuids or ())
    data = (getattr(info, "service_data", None) or {}).get(ADV_UUID, b"")
    signature = data[10:14] if data.startswith(b"AQ") else b""
    if (
        name.startswith("FLOW HEATER BT")
        or HEATER_SERVICES[1] in services
        or signature == bytes.fromhex("0400e0a0")
    ):
        return "Flow Heater BT"
    if (
        name.startswith("ULTRAMAX BT")
        or services.intersection(SERVICES.values())
        or signature == bytes.fromhex("0700e0a2")
    ):
        return "UltraMax BT"
    return None


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @classmethod
    @callback
    def async_supports_options_flow(cls, config_entry):
        return True

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Options()

    async def async_step_bluetooth(self, discovery_info):
        self.model = family(discovery_info)
        if not self.model:
            return self.async_abort(reason="incompatible")
        self.address = format_mac(discovery_info.address).upper()
        await self.async_set_unique_id(self.address)
        self._abort_if_unique_id_configured()
        self.context["title_placeholders"] = {
            "address": self.address,
            "model": self.model,
        }
        return await self.async_step_bluetooth_confirm()

    async def probe(self, address):
        try:
            self.heater = await Probe(lambda: connect(self.hass, address)).read()
        except InvalidFrame:
            return "incompatible"
        except Offline:
            return "cannot_connect"
        return None

    def finish(self, address):
        self._abort_if_unique_id_configured()
        model = "Flow Heater BT" if self.heater else "UltraMax BT"
        data = {"address": address}
        if self.heater:
            data["kind"] = HEATER
        return self.async_create_entry(title=f"{model} {address[-5:]}", data=data)

    async def async_step_bluetooth_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            if not (error := await self.probe(self.address)):
                return self.finish(self.address)
            errors["base"] = error
        return self.async_show_form(
            step_id="bluetooth_confirm",
            data_schema=vol.Schema({}),
            description_placeholders={"address": self.address, "model": self.model},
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
                if family(info)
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
        if is_heater(self.config_entry):
            return await self.async_step_heater(user_input)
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

    async def async_step_heater(self, user_input=None):
        if not is_heater(self.config_entry):
            return self.async_abort(reason="read_only")
        if user_input is not None:
            return self.async_create_entry(
                title="", data={HEATER_CONTROL: user_input.get(HEATER_CONTROL) is True}
            )
        return self.async_show_form(
            step_id="heater",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        HEATER_CONTROL,
                        default=self.config_entry.options.get(HEATER_CONTROL, False),
                    ): bool
                }
            ),
        )

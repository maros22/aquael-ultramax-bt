"""Replay redacted GATT responses from Flow 03/05c, plus optional simulated fields."""

import importlib.util
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from custom_components.aquael_bt import CONTROL, DOMAIN
from custom_components.aquael_bt.heater import (
    ADV_UUID,
    BINARY,
    HEAT,
    OPTIONAL,
    SCHEDULE,
    SENSORS,
    SERVICES,
    Heater,
    InvalidFrame,
    Probe,
    decode_summaries,
)
from tests.fake import Fake

HEAT03 = bytes.fromhex("01 60 09 00 00 fc 08 00 00 32 00 00 00 66 09 00 00 65 09 00 00")
HEAT05 = bytes.fromhex("01 60 09 00 00 fc 08 00 00 32 00 00 00 66 09 00 00 67 09 00 00")
TIMES = bytes.fromhex("01 80 70 00 00 50 27 01 00 8c 0a 00 00")


class Replay:
    def __init__(self):
        self.opened = self.closed = 0
        self.services = self
        self.writes = []
        self.reads = []
        self.data = {HEAT: HEAT03, SCHEDULE: TIMES}
        for (_, uuid), payload in zip(
            OPTIONAL.values(), ("01", "0a000000", "00", "01"), strict=True
        ):
            self.data[uuid] = bytes.fromhex(payload)

    def get_service(self, uuid):
        return self if uuid in SERVICES.values() else None

    def get_characteristic(self, uuid):
        if uuid in self.data:
            return SimpleNamespace(properties=["read", "write"])

    async def connect(self, *args, **kwargs):
        self.opened += 1
        return self

    async def disconnect(self):
        self.closed += 1

    async def read_gatt_char(self, uuid):
        self.reads.append(uuid)
        return bytearray(self.data[uuid])

    async def forbidden(self, *args, **kwargs):
        self.writes.append(args)
        raise AssertionError("Unexpected write or subscription")

    write_gatt_char = write_gatt_descriptor = start_notify = forbidden


class TestHeating(unittest.IsolatedAsyncioTestCase):
    async def test_replay(self):
        mock = Replay()
        self.assertTrue(await Probe(mock.connect).read())
        h = Heater(mock.connect)
        self.assertFalse(hasattr(h, "change"))
        for payload in (HEAT03, HEAT05):
            mock.data[HEAT] = payload
            self.assertEqual(
                await h.read(),
                {
                    "water_temperature": 24.06,
                    "heater_day": 24.0,
                    "heater_night": 23.0,
                    "heater_enabled": True,
                    "heater_limit": 50,
                    "heater_mode": "day_night",
                    "heater_start": "08:00:00",
                    "heater_end": "21:00:00",
                    "heater_transition": 45,
                    "heater_calibration": 0.1,
                    "heater_alarm": True,
                    "heater_sound": False,
                    "heater_unit": "°C",
                },
            )
        self.assertEqual(mock.opened, mock.closed)
        self.assertFalse(mock.writes)

    async def test_partial(self):
        mock = Replay()
        mock.data = {
            HEAT: b"\x00" + HEAT03[1:],
            SCHEDULE: b"\x00" + TIMES[1:],
            OPTIONAL["heater_sound"][1]: b"\x02",
        }
        state = await Heater(mock.connect).read()
        self.assertFalse(state["heater_enabled"])
        self.assertEqual(state["heater_mode"], "fixed")
        self.assertTrue(all(state[k] is None for k in OPTIONAL))
        mock.data.pop(SCHEDULE)
        with self.assertRaises(InvalidFrame):
            await Heater(mock.connect).read()
        self.assertEqual(mock.opened, mock.closed)
        self.assertFalse(mock.writes)

    async def test_bad_values(self):
        for h, s in [
            (HEAT03[:-1], TIMES),
            (HEAT03, TIMES[:-1]),
            (HEAT03, b"\x02" + TIMES[1:]),
            (b"\x02" + HEAT03[1:], TIMES),
            (HEAT03, TIMES[:1] + b"\xff" * 4 + TIMES[5:]),
        ]:
            with self.assertRaises(InvalidFrame):
                decode_summaries(h, s)


@unittest.skipUnless(importlib.util.find_spec("homeassistant"), "Requires HA Core")
class TestCombined(unittest.IsolatedAsyncioTestCase):
    async def test_mixed_install(self):
        from homeassistant import bootstrap, config_entries, loader
        from homeassistant.components import bluetooth
        from homeassistant.core import HomeAssistant
        from homeassistant.exceptions import ServiceValidationError
        from homeassistant.helpers import entity_registry as er

        from custom_components.aquael_bt import coordinator
        from custom_components.aquael_bt.config_flow import Flow, family

        a, b = "AA:BB:CC:00:11:22", "AA:BB:CC:FF:11:22"
        heater = Replay()
        pump = Fake()
        ads = {
            a: SimpleNamespace(name="ULTRAMAX BT", address=a, service_uuids=[]),
            b: SimpleNamespace(
                name="",
                address=b,
                service_uuids=[],
                service_data={
                    ADV_UUID: bytes.fromhex("415165c6aabbccff11220400e0a0053366090000")
                },
            ),
        }
        self.assertEqual(family(ads[b]), "Flow Heater BT")

        async def route(client, device, *args, **kwargs):
            return await (heater if device.address == b else pump).connect()

        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(
                bluetooth,
                "async_ble_device_from_address",
                side_effect=lambda hass, addr, **kw: ads[addr],
            ),
            patch.object(
                bluetooth,
                "async_discovered_service_info",
                return_value=list(ads.values()),
            ),
            patch.object(coordinator, "establish_connection", route),
        ):
            hass = HomeAssistant(tmp)
            hass.config.skip_pip = True
            loader.async_setup(hass)
            hass.config_entries = config_entries.ConfigEntries(hass, {})
            await loader.async_get_custom_components(hass)
            await bootstrap.async_load_base_functionality(hass)
            hass.config.components.add("bluetooth")
            flow = hass.config_entries.flow
            entries = []
            for addr in [a, b]:
                form = await flow.async_init(
                    DOMAIN, context={"source": "bluetooth"}, data=ads[addr]
                )
                self.assertEqual(form["step_id"], "bluetooth_confirm")
                self.assertEqual(heater.opened, 0)
                result = await flow.async_configure(form["flow_id"], {})
                self.assertEqual(result["type"], "create_entry", result)
                entries.append(result["result"])
                await hass.async_block_till_done()
            f, h = entries
            self.assertEqual(h.state.value, "loaded")
            self.assertTrue(Flow.async_supports_options_flow(h))
            self.assertTrue(Flow.async_supports_options_flow(f))
            registry = er.async_get(hass)
            ids = er.async_entries_for_config_entry(registry, h.entry_id)
            self.assertEqual(len(ids), len(SENSORS) + len(BINARY))
            self.assertEqual({e.domain for e in ids}, {"sensor", "binary_sensor"})
            self.assertEqual(len(hass.states.async_all()), 34)
            self.assertEqual({e.translation_key for e in ids}, set(BINARY + SENSORS))
            self.assertEqual(len({e.device_id for e in ids}), 1)
            temp = registry.async_get_entity_id(
                "sensor", DOMAIN, b + "_water_temperature"
            )
            self.assertAlmostEqual(float(hass.states.get(temp).state), 24.06)
            hass.config_entries.async_update_entry(h, options={CONTROL: True})
            with self.assertRaises(ServiceValidationError):
                await h.runtime_data.change("heater_enabled", False)
            heater.data[HEAT] = b"bad"
            await h.runtime_data.async_refresh()
            self.assertEqual(hass.states.get(temp).state, "unavailable")
            self.assertEqual(
                sum(s.state == "unavailable" for s in hass.states.async_all()), 13
            )
            heater.data[HEAT] = HEAT05
            await h.runtime_data.async_refresh()
            self.assertEqual(float(hass.states.get(temp).state), 24.06)
            from custom_components.aquael_bt import HEATER_CONTROL
            from tests.test_heater_control import Writable

            self.assertFalse(heater.writes)
            heater = Writable()
            options = hass.config_entries.options
            form = await options.async_init(h.entry_id)
            self.assertEqual(form["step_id"], "heater")
            await options.async_configure(form["flow_id"], {HEATER_CONTROL: True})
            await hass.async_block_till_done()
            self.assertEqual(len(hass.states.async_all()), 46)
            self.assertFalse(heater.writes)
            for platform, key, action, data in [
                ("select", "heater_unit", "select_option", {"option": "°F"}),
                ("select", "heater_unit", "select_option", {"option": "°C"}),
                ("switch", "heater_sound", "turn_on", {}),
                ("number", "heater_day", "set_value", {"value": 24.1}),
                ("time", "heater_start", "set_value", {"time": "09:00:00"}),
            ]:
                eid = registry.async_get_entity_id(platform, DOMAIN, b + "_set_" + key)
                await hass.services.async_call(
                    platform, action, {"entity_id": eid, **data}, blocking=True
                )
            self.assertEqual(
                [data for _, data in heater.writes],
                ["00", "01", "01", "6a090000", "907e0000"],
            )
            form = await options.async_init(h.entry_id)
            await options.async_configure(form["flow_id"], {HEATER_CONTROL: False})
            await hass.async_block_till_done()
            # HA retains registered controls as unavailable after opt-out.
            states = hass.states.async_all()
            self.assertEqual(sum(s.state != "unavailable" for s in states), 34)
            self.assertTrue(all(
                hass.states.get(e.entity_id) is None
                or hass.states.get(e.entity_id).state == "unavailable"
                for e in er.async_entries_for_config_entry(registry, h.entry_id)
                if e.translation_key.startswith("set_heater_")
            ))
            with self.assertRaises(ServiceValidationError):
                await h.runtime_data.change("heater_unit", "°F")
            for entry in entries:
                self.assertTrue(await hass.config_entries.async_unload(entry.entry_id))
            await hass.async_block_till_done()
            self.assertEqual(heater.opened, heater.closed)
            self.assertEqual(len(heater.writes), 5)
            self.assertFalse(pump.writes)

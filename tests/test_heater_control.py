"""Simulate captured writes and several failure modes without a radio."""

import unittest
from datetime import time
from types import SimpleNamespace

from custom_components.aquael_bt.heater import HEAT, SCHEDULE
from custom_components.aquael_bt.heater_control import (
    TARGETS,
    ControlledHeater,
    Rejected,
)
from tests.test_heater import Replay


class Writable(Replay):
    ignore = False
    timeout = False

    def get_characteristic(self, uuid):
        if uuid in [v[1] for v in TARGETS.values()]:
            return SimpleNamespace(properties=["read", "write"])
        return super().get_characteristic(uuid)

    async def write_gatt_char(self, uuid, data, response):
        assert response
        self.writes.append((uuid, data.hex()))
        if not self.ignore:
            if uuid in self.data:
                self.data[uuid] = data
            else:
                g = HEAT if uuid[3] == "1" else SCHEDULE
                idx = int(uuid[7])
                offset = 0 if idx == 1 else 1 + 4 * (idx - 2)
                block = bytearray(self.data[g])
                block[offset : offset + len(data)] = data
                self.data[g] = block
        if self.timeout:
            raise TimeoutError


class WriteTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.mock = Writable()
        self.device = ControlledHeater(self.mock.connect, lambda: True)
        self.initial = await self.device.read()

    async def test_captured_transactions(self):
        cases = [
            ("heater_enabled", False, "b3a10001", "00"),
            ("heater_enabled", True, "b3a10001", "01"),
            ("heater_day", 23.9, "b3a10002", "56090000"),
            ("heater_night", 23.1, "b3a10003", "06090000"),
            ("heater_limit", 100, "b3a10004", "64000000"),
            ("heater_unit", "°F", "b3a30006", "00"),
            ("heater_unit", "°C", "b3a30006", "01"),
            ("heater_sound", True, "b3a30008", "01"),
            ("heater_alarm", False, "b3a50001", "00"),
            ("heater_calibration", 0, "b3a30007", "00000000"),
            ("heater_calibration", 0.1, "b3a30007", "0a000000"),
            ("heater_start", time(9), "b3a20002", "907e0000"),
            ("heater_end", time(22), "b3a20003", "60350100"),
            ("heater_transition", 60, "b3a20004", "100e0000"),
            ("heater_mode", "fixed", "b3a20001", "00"),
            ("heater_mode", "day_night", "b3a20001", "01"),
        ]
        previous = self.initial
        for key, value, uid, hexval in cases:
            after, ok = await self.device.change(key, value, previous)
            self.assertTrue(ok, key)
            self.assertEqual(
                self.mock.writes[-1], (uid + "-8df0-11ee-b9d1-0242ac120002", hexval)
            )
            self.assertEqual([k for k in after if after[k] != previous[k]], [key])
            previous = after
        self.assertEqual(len(self.mock.writes), len(cases))
        self.assertEqual(self.mock.opened, self.mock.closed)

    async def test_refused(self):
        for key, value in [
            ("heater_day", 18.9),
            ("heater_day", 33.1),
            ("heater_day", 23.15),
            ("heater_end", time(8, 30)),
            ("heater_start", time(22)),
            ("heater_transition", 70),
            ("heater_enabled", 1),
            ("heater_unit", "°K"),
            ("heater_limit", 75),
            ("heater_calibration", -0.1),
            ("heater_night", float("nan")),
            ("filtration", True),
        ]:
            with self.assertRaises(Rejected):
                await self.device.change(key, value, self.initial)
        self.device.enabled = lambda: False
        with self.assertRaises(Rejected):
            await self.device.change("heater_unit", "°F", self.initial)
        self.assertFalse(self.mock.writes)

    async def test_stale_and_noop(self):
        _, ok = await self.device.change("heater_unit", "°C", self.initial)
        self.assertTrue(ok)
        _, ok = await self.device.change(
            "heater_unit", "°F", dict(self.initial, heater_limit=100)
        )
        self.assertFalse(ok)
        self.assertFalse(self.mock.writes)

    async def test_lost_reply(self):
        self.mock.timeout = True
        state, ok = await self.device.change("heater_unit", "°F", self.initial)
        self.assertTrue(ok)
        self.assertEqual(state["heater_unit"], "°F")
        self.assertEqual(len(self.mock.writes), 1)

    async def test_ignored(self):
        self.mock.ignore = True
        state, ok = await self.device.change("heater_unit", "°F", self.initial)
        self.assertFalse(ok)
        self.assertEqual(state, self.initial)
        self.assertEqual(len(self.mock.writes), 1)

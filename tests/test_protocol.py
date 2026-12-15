"""Offline regression tests for integration code using synthetic settings."""

import asyncio
import unittest
from datetime import time

from custom_components.aquael_bt import protocol as p
from custom_components.aquael_bt.transport import Filter, Offline, Rejected
from tests.fake import IDS, Fake


class Tests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.fake = Fake()
        self.device = Filter(self.fake.connect, lambda: True)

    async def asyncTearDown(self):
        self.assertEqual(self.fake.opened, self.fake.closed)

    async def test_modes(self):
        for index, name in enumerate(("straight", "square", "sine", "dashed")):
            fake = Fake(index)
            state = await Filter(fake.connect).read()
            self.assertEqual(len(state), 21)
            self.assertEqual(p.display("wave_mode", state["wave_mode"]), name)
            self.assertEqual(fake.writes, [])
            self.assertEqual(fake.opened, fake.closed)

    async def test_timer_concurrency(self):
        s = await self.device.read()
        self.assertEqual([s[k] for k in p.FLAGS], [1, 0, 1, 0])
        self.assertEqual([s[k] // 3600 for k in p.TIMES], [6, 8, 12, 18])
        self.assertEqual(s["feeding_enabled"], 1)
        self.assertEqual(p.display("feeding_power", s["feeding_power"]), 30)
        await asyncio.gather(
            *(self.device.change(k, False) for k in ("timer_1", "timer_3"))
        )
        self.assertEqual(
            [v for k, v in self.fake.writes],
            ["00000100", "00000000"],
        )

    async def test_no_startup_writes(self):
        device = Filter(self.fake.connect)
        self.fake.fail = 1
        await device.read()
        await device.read()
        with self.assertRaises(Rejected):
            await device.change("filtration", False)
        await device.close()
        with self.assertRaises(Offline):
            await device.read()
        self.assertFalse(self.fake.writes)

    async def test_partial(self):
        f = Fake(1)
        f.lose_ack = 1
        state, ok = await Filter(f.connect, lambda: True).change("day_min", 60)
        self.assertFalse(ok)
        self.assertEqual(f.opened, 2)
        self.assertEqual(f.closed, 2)
        self.assertEqual(f.writes, [("day_min", "9a09")])
        self.assertEqual(state["day_min"], 2458)

    async def test_readback_mismatch(self):
        self.fake.ignore = True
        s, ok = await self.device.change("filtration", False)
        self.assertFalse(ok)
        self.assertEqual(s["filtration"], 1)
        self.assertEqual(len(self.fake.writes), 1)

    async def test_bad_frame(self):
        for g in p.FIELDS:
            for d in (
                self.fake.frames[g][:-1],
                self.fake.frames[g] + bytes(1),
                bytes([2]) + self.fake.frames[g][1:],
            ):
                with self.assertRaises(p.InvalidFrame):
                    p.decode(g, d)
        self.fake.frames[p.FEED][3] = 2
        with self.assertRaises(p.InvalidFrame):
            await self.device.change("timer_2", True)
        self.fake.missing = True
        with self.assertRaises(p.InvalidFrame):
            await self.device.read()
        self.assertFalse(self.fake.writes)

    async def test_unknown_mode_time_power_and_zero(self):
        for g, index, v in [(p.FLOW, 1, 4), (p.DAY, 1, 86400), (p.FEED, 21, 4097)]:
            data = self.fake.frames[g].copy()
            data[index : index + 4] = v.to_bytes(4, "little")
            with self.assertRaises(p.InvalidFrame):
                p.decode(g, data)
        self.assertEqual(p.display("time_1", 0), time(0))
        self.assertIs(p.display("filtration", 0), False)

    async def test_restrictions(self):
        for k, v in [
            ("day_min", 50.5),
            ("day_max", 49),
            ("wave_period", 30),
            ("feeding_power", 51),
            ("transition", 10.5),
            ("timer_1", 0),
            ("time_2", 86400),
            ("wave_mode", "fixed"),
        ]:
            with self.assertRaises(Rejected):
                await self.device.change(k, v)
        self.assertFalse(self.fake.writes)
        await self.device.change("wave_mode", "square")
        with self.assertRaises(Rejected):
            await self.device.change("night_min", 60)
        for mode in ("dashed", "sine"):
            await self.device.change("wave_mode", mode)
            with self.assertRaises(Rejected):
                await self.device.change("day_max", 65)

    async def test_end_to_end_all_targets(self):
        for k, v in [
            ("filtration", False),
            ("day_max", 75),
            ("night_max", 70),
            ("wave_mode", "square"),
            ("day_min", 60.03),
            ("night_min", 60.13),
            ("wave_period", 30),
            ("day_night", "fixed"),
            ("day_night", "day_night"),
            ("sunrise_start", time(9)),
            ("sunset_end", time(22)),
            ("sunset_end", time(21, 20)),
            ("transition", 20),
            ("feeding_enabled", False),
            ("feeding_power", 50),
            ("timer_1", False),
            *((k, time(13)) for k in p.TIMES),
        ]:
            state, ok = await self.device.change(k, v)
            self.assertTrue(ok)
            self.assertEqual(state[k], p.raw_value(k, v))
        self.assertEqual({k for k, _ in self.fake.writes}, set(IDS) - set(p.FIELDS))
        self.assertIn(("sunset_end", "002c0100"), self.fake.writes)
        self.assertIn(("transition", "b004"), self.fake.writes)
        self.assertIn(("feeding_power", "00080000"), self.fake.writes)

    async def test_keep_raw(self):
        f = Fake(1)
        device = Filter(f.connect, lambda: True)
        await device.change("day_max", 75.88)
        self.assertFalse(f.writes)
        await device.change("day_min", 60.03)
        self.assertEqual(f.writes, [("day_min", "9b09"), ("day_max", "240c")])
        await device.change("day_max", 85)
        self.assertEqual(f.writes[-2:], [("day_min", "9b09"), ("day_max", "9a0d")])

    async def test_same_timer_is_noop(self):
        _, ok = await self.device.change("time_3", time(12))
        self.assertTrue(ok)
        self.assertEqual(self.fake.writes, [])

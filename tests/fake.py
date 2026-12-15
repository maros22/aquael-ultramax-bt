"""Memory-only GATT simulator. All data is synthetic."""

import asyncio
import struct
from custom_components.aquael_bt.protocol import UUID as IDS

NAMES = {v: k for k, v in IDS.items()}
OFFSETS = {}
for g, start, fields in [
    ("flow_state", 1, "wave_mode day_max day_min night_max night_min wave_period"),
    ("day_night_state", 1, "sunrise_start sunset_end transition"),
    ("feeding_state", 1, "timer_flags time_1 time_2 time_3 time_4 feeding_power"),
]:
    for i, k in enumerate(fields.split()):
        OFFSETS[k] = (g, start + 4 * i, 4)
for k, g in zip(
    ("filtration", "day_night", "feeding_enabled"),
    ("flow_state", "day_night_state", "feeding_state"),
):
    OFFSETS[k] = (g, 0, 1)


class Fake:
    def __init__(self, mode=0):
        self.frames = {
            "flow_state": bytearray(struct.pack("<B6I", 1, mode, 3108, 2048, 2250, 2048, 27)),
            "day_night_state": bytearray(struct.pack("<B3I", 1, 25200, 72000, 600)),
            "feeding_state": bytearray(struct.pack("<5B5I", 1, 1, 0, 1, 0, 21600, 28800, 43200, 64800, 1229)),
        }
        self.services = self
        self.opened = self.closed = self.fail = self.lose_ack = 0
        self.writes = []
        self.reads = []
        self.ignore = self.missing = False

    async def connect(self, *args, **kwargs):
        assert self.opened == self.closed
        self.opened += 1
        return self

    def get_service(self, uuid):
        return None if self.missing else self

    def get_characteristic(self, uuid):
        return NAMES.get(uuid)

    async def disconnect(self):
        self.closed += 1

    async def read_gatt_char(self, uuid):
        await asyncio.sleep(0)
        self.reads.append(NAMES[uuid])
        if self.fail:
            self.fail -= 1
            raise OSError()
        return self.frames[NAMES[uuid]].copy()

    async def write_gatt_char(self, uuid, data, *, response):
        assert response is True
        key = NAMES[uuid]
        self.writes.append((key, data.hex()))
        g, pos, n = OFFSETS[key]
        if not self.ignore:
            self.frames[g][pos : pos + n] = data.ljust(n, b"\x00")
        if len(self.writes) == self.lose_ack:
            raise TimeoutError()

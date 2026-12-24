"""One explicitly requested Flow Heater setting per verified GATT transaction."""

import asyncio
from datetime import time
from decimal import Decimal

from .heater import BINARY, OPTIONAL, SUFFIX, Heater, characteristic
from .transport import InvalidFrame, Offline, Rejected

# Only calibrated values observed on the wire (0 and +0.1) are offered.
NUMBERS = {
    "heater_day": (19, 33, 0.1, "°C"),
    "heater_night": (19, 33, 0.1, "°C"),
    "heater_limit": (50, 500, 50, "W"),
    "heater_transition": (15, 180, 15, "min"),
    "heater_calibration": (0, 0.1, 0.1, "°C"),
}
TIMES = ("heater_start", "heater_end")
OPTIONS = {"heater_unit": ("°F", "°C"), "heater_mode": ("fixed", "day_night")}
TARGETS = {
    **{
        key: (1, f"b3a1000{i}{SUFFIX}")
        for i, key in enumerate(
            ("heater_enabled", "heater_day", "heater_night", "heater_limit"), 1
        )
    },
    **{
        key: (2, f"b3a2000{i}{SUFFIX}")
        for i, key in enumerate(("heater_mode", *TIMES, "heater_transition"), 1)
    },
    **OPTIONAL,
}
SCHEDULE = (*TIMES, "heater_transition")


def encode(key, value, before):
    if key not in TARGETS or before.get(key) is None:
        raise Rejected("heater_invalid")
    if key in BINARY and type(value) is bool:
        raw = int(value)
    elif key in OPTIONS and value in OPTIONS[key]:
        raw = OPTIONS[key].index(value)
    elif (
        key in TIMES
        and isinstance(value, time)
        and not (value.second or value.microsecond or value.tzinfo)
    ):
        raw = value.hour * 3600 + value.minute * 60
        value = value.isoformat()
    elif key in NUMBERS and type(value) in (float, int):
        low, high, step, _ = NUMBERS[key]
        if not low <= value <= high or Decimal(str(value)) % Decimal(str(step)):
            raise Rejected("heater_invalid")
        factor = (
            1 if key == "heater_limit" else 60 if key == "heater_transition" else 100
        )
        raw = round(value * factor)
    else:
        raise Rejected("heater_invalid")
    if key in (*SCHEDULE, "heater_night") and before["heater_mode"] != "day_night":
        raise Rejected("heater_invalid")
    if key in SCHEDULE or (key == "heater_mode" and value == "day_night"):
        new = {**before, key: value}
        start, end = [time.fromisoformat(new[k]) for k in TIMES]
        minutes = (end.hour - start.hour) * 60 + end.minute - start.minute
        if minutes <= 0 or minutes < 2 * new["heater_transition"]:
            raise Rejected("heater_invalid")
    return raw.to_bytes(1 if key in BINARY or key in OPTIONS else 4, "little"), value


class ControlledHeater(Heater):
    def __init__(self, connect, enabled):
        super().__init__(connect)
        self.enabled = enabled

    def guard(self):
        if self.closed or not self.enabled():
            raise Rejected("read_only")

    async def change(self, key, value, cached):
        async with self.lock:
            self.guard()
            started = False
            try:
                async with self.session() as client:
                    before = await self.snapshot(client)
                    payload, desired = encode(key, value, before)
                    if before[key] == desired:
                        return before, True
                    if not cached or any(before[k] != cached.get(k) for k in TARGETS):
                        return before, False
                    group, uuid = TARGETS[key]
                    char = characteristic(client, group, uuid)
                    if char is None or "write" not in char.properties:
                        raise Rejected("heater_invalid")
                    self.guard()
                    started = True
                    await asyncio.wait_for(
                        client.write_gatt_char(uuid, payload, response=True), 10
                    )
                    after = await self.snapshot(client)
            except Exception as exc:
                if not started:
                    if isinstance(exc, (InvalidFrame, Rejected)):
                        raise
                    raise Offline() from exc
                # A timeout may mean that the peripheral applied the command.
                # Never resend. Reconnect for a separate, read-only snapshot.
                after = await self._read()
            verified = after[key] == desired and all(
                before[k] == after[k] for k in TARGETS if k != key
            )
            return after, verified

"""AquaEL Flow Heater BT. Polling only, no clock sync or subscriptions."""

import asyncio
import logging
import struct

from .protocol import InvalidFrame
from .transport import Filter, Reader

SUFFIX = "-8df0-11ee-b9d1-0242ac120002"
ADV_UUID = "0000a0b7-0000-1000-8000-00805f9b34fb"
SERVICES = {i: f"b3a{i}0000{SUFFIX}" for i in (1, 2, 3, 5)}
HEAT = "b3a100ee" + SUFFIX
SCHEDULE = "b3a200ee" + SUFFIX
OPTIONAL = {
    "heater_unit": (3, "b3a30006" + SUFFIX),
    "heater_calibration": (3, "b3a30007" + SUFFIX),
    "heater_sound": (3, "b3a30008" + SUFFIX),
    "heater_alarm": (5, "b3a50001" + SUFFIX),
}
BINARY = ("heater_enabled", "heater_alarm", "heater_sound")
SENSORS = (
    "water_temperature",
    "heater_day",
    "heater_night",
    "heater_limit",
    "heater_mode",
    "heater_start",
    "heater_end",
    "heater_transition",
    "heater_unit",
    "heater_calibration",
)


def clock(seconds):
    if not 0 <= seconds < 86400:
        raise InvalidFrame("clock")
    return f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}"


def decode_summaries(heat, schedule):
    # Captures 03 and 05c. The second probe reading has no confirmed purpose.
    if len(heat) != 21 or len(schedule) != 13:
        raise InvalidFrame("heater frame size")
    enabled, day, night, limit, water, _ = struct.unpack("<B5I", heat)
    mode, start, end, transition = struct.unpack("<B3I", schedule)
    if (
        enabled > 1
        or mode > 1
        or not 1800 <= day <= 3400
        or not 1800 <= night <= 3400
        or not 0 < limit <= 500
        or transition > 86400
    ):
        raise InvalidFrame("heater settings")
    return {
        "heater_enabled": bool(enabled),
        "heater_day": day / 100,
        "heater_night": night / 100,
        "heater_limit": limit,
        "water_temperature": water / 100 if 0 < water <= 6000 else None,
        "heater_mode": ("fixed", "day_night")[mode],
        "heater_start": clock(start),
        "heater_end": clock(end),
        "heater_transition": transition / 60,
    }


def decode_optional(key, value):
    if key == "heater_calibration":
        if len(value) == 4:
            raw = int.from_bytes(value, "little", signed=True)
            if -1000 <= raw <= 1000:
                return raw / 100
        return None
    if value not in (b"\x00", b"\x01"):
        return None
    return ("°F", "°C")[value[0]] if key == "heater_unit" else bool(value[0])


def characteristic(client, group, uuid):
    service = client.services.get_service(SERVICES[group])
    return service.get_characteristic(uuid) if service is not None else None


class Heater(Reader):
    async def snapshot(self, client):
        for group, uuid in ((1, HEAT), (2, SCHEDULE)):
            if characteristic(client, group, uuid) is None:
                raise InvalidFrame("Flow Heater BT")
        heat = await asyncio.wait_for(client.read_gatt_char(HEAT), 10)
        schedule = await asyncio.wait_for(client.read_gatt_char(SCHEDULE), 10)
        result = decode_summaries(heat, schedule)
        # Read individual settings instead of guessing offsets in the setup block.
        for key, (group, uuid) in OPTIONAL.items():
            result[key] = None
            char = characteristic(client, group, uuid)
            if char is None or "read" not in char.properties:
                continue
            try:
                payload = await asyncio.wait_for(client.read_gatt_char(uuid), 5)
            except Exception:
                logging.getLogger(__name__).debug(
                    "Optional read failed: %s", key, exc_info=True
                )
                # A missing optional field must not hide a successful water reading.
                continue
            result[key] = decode_optional(key, payload)
        return result


class Probe(Reader):
    """Select the profile by GATT after explicit confirmation, even for manual MACs."""

    async def snapshot(self, client):
        heater = characteristic(client, 1, HEAT) is not None
        reader = Heater(self.connect) if heater else Filter(self.connect)
        await reader.snapshot(client)
        return heater

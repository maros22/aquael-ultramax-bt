"""UltraMax BT protocol v5. Keep original integer values until presentation."""

import struct
from datetime import time

FLOW = "flow_state"
DAY = "day_night_state"
FEED = "feeding_state"
FLAGS = tuple(f"timer_{i}" for i in range(1, 5))
TIMES = tuple(f"time_{i}" for i in range(1, 5))
CLOCKS = ("sunrise_start", "sunset_end", *TIMES)
SWITCHES = ("filtration", "feeding_enabled", *FLAGS)
MODES = {
    "wave_mode": ("straight", "square", "sine", "dashed"),
    "day_night": ("fixed", "day_night"),
}
PUMPS = ("day_max", "day_min", "night_max", "night_min")
POWERS = (*PUMPS, "feeding_power")
LIMITS = {
    **dict.fromkeys(PUMPS, (50, 100, "%")),
    "wave_period": (14, 60, "s"),
    "transition": (10, 20, "min"),
    "feeding_power": (30, 50, "%"),
}
FIELDS = {
    FLOW: ("filtration", "wave_mode", *PUMPS, "wave_period"),
    DAY: ("day_night", *CLOCKS[:2], "transition"),
    FEED: ("feeding_enabled", *FLAGS, *TIMES, "feeding_power"),
}
FORMATS = {FLOW: "<B6I", DAY: "<B3I", FEED: "<5B5I"}
GROUP = {k: g for g, keys in FIELDS.items() for k in keys}
TARGETS = {**FIELDS, FEED: ("feeding_enabled", "timer_flags", *TIMES, "feeding_power")}
SERVICES = {
    g: f"19b{i}0000-98b5-11ed-a8fc-0242ac120002" for i, g in enumerate(FIELDS, 1)
}
UUID = {}
for group, service in SERVICES.items():
    UUID[group] = service[:6] + "ee" + service[8:]
    for index, key in enumerate(TARGETS[group], 1):
        UUID[key] = service[:6] + f"{index:02x}" + service[8:]


class InvalidFrame(ValueError):
    """Truncated or unrecognised summary."""


def decode(group, payload):
    try:
        values = struct.unpack(FORMATS[group], payload)
    except struct.error as exc:
        raise InvalidFrame(group) from exc
    state = dict(zip(FIELDS[group], values))
    for k, v in state.items():
        limit = (
            1
            if k in SWITCHES
            else len(MODES[k]) - 1
            if k in MODES
            else 86399
            if k in CLOCKS
            else 4096
            if k in POWERS
            else 65535
        )
        if v > limit:
            raise InvalidFrame(k)
    if group == FLOW and state["wave_mode"] == 1:
        for period in ("day", "night"):
            if state[period + "_min"] > state[period + "_max"]:
                raise InvalidFrame(period)
    return state


def display(k, v):
    if k in CLOCKS:
        return time(v // 3600, v // 60 % 60, v % 60)
    if k in SWITCHES:
        return bool(v)
    if k in MODES:
        return MODES[k][v]
    if k in POWERS:
        return round(v * 100 / 4096, 2)
    if k == "transition":
        return v / 60
    return v


def raw_value(k, value):
    if k in CLOCKS:
        if not isinstance(value, time) or value.tzinfo or value.microsecond:
            raise ValueError(k)
        return value.hour * 3600 + value.minute * 60 + value.second
    if k in SWITCHES:
        if type(value) is not bool:
            raise ValueError(k)
        return int(value)
    if k in MODES:
        return MODES[k].index(value)
    lo, hi, _ = LIMITS[k]
    if type(value) not in (int, float) or not lo <= value <= hi:
        raise ValueError(k)
    if k in POWERS:
        return round(value * 4096 / 100)
    if int(value) != value:
        raise ValueError(k)
    return int(value) * (60 if k == "transition" else 1)


def encode(k, v):
    if k == "timer_flags":
        if len(v) != 4 or any(x not in (0, 1) for x in v):
            raise ValueError(k)
        return bytes(v)
    width = (
        1
        if k in SWITCHES or k in MODES
        else 4
        if k in CLOCKS or k == "feeding_power"
        else 2
    )
    return v.to_bytes(width, "little")


def plan(state, k, value):
    """Return ordered packets and all fields that must match after writing."""
    raw = raw_value(k, value)
    if state[k] == raw:
        return [], {}
    if k in FLAGS:
        expected = {f: raw if f == k else state[f] for f in FLAGS}
        return [
            ("timer_flags", encode("timer_flags", tuple(expected.values())))
        ], expected
    mode = state["wave_mode"]
    if k == "wave_period" and mode not in (1, 3):
        raise ValueError(k)
    if k in PUMPS:
        if mode == 1:
            period = k.split("_")[0]
            low, high = period + "_min", period + "_max"
            expected = {low: state[low], high: state[high]}
            expected[k] = raw
            if not 2048 <= expected[low] <= expected[high] <= 4096:
                raise ValueError(k)
            return [(f, encode(f, v)) for f, v in expected.items()], expected
        if mode != 0 or k.endswith("_min"):
            raise ValueError(k)
    if k == "wave_mode" and raw == 1:
        for period in ("day", "night"):
            if state[period + "_min"] > state[period + "_max"]:
                raise ValueError(k)
    return [(k, encode(k, raw))], {k: raw}

"""One short GATT connection per transaction, including readback."""

import asyncio
from contextlib import asynccontextmanager, suppress

from .protocol import FIELDS, SERVICES, TARGETS, UUID, InvalidFrame, decode, plan


class Offline(Exception):
    """Connection or read failure."""


class Rejected(Exception):
    """Operation refused or write not verified."""


class Reader:
    def __init__(self, connect):
        self.connect = connect
        self.closed = False
        self.lock = asyncio.Lock()

    @asynccontextmanager
    async def session(self):
        if self.closed:
            raise Offline()
        client = await asyncio.wait_for(self.connect(), 25)
        try:
            yield client
        finally:
            with suppress(Exception):
                await asyncio.wait_for(client.disconnect(), 6)

    async def _read(self):
        for attempt in range(2):
            try:
                async with self.session() as client:
                    return await self.snapshot(client)
            except InvalidFrame:
                raise
            except Exception as exc:
                if attempt or self.closed:
                    raise Offline() from exc
                await asyncio.sleep(0.5)

    async def read(self):
        async with self.lock:
            return await self._read()

    async def close(self):
        self.closed = True
        async with self.lock:
            pass


class Filter(Reader):
    def __init__(self, connect, enabled=lambda: False):
        super().__init__(connect)
        self.enabled = enabled

    @staticmethod
    def validate(client):
        for g, uuid in SERVICES.items():
            service = client.services.get_service(uuid)
            if service is None or any(
                service.get_characteristic(UUID[k]) is None for k in (g, *TARGETS[g])
            ):
                raise InvalidFrame(g)

    async def snapshot(self, client):
        self.validate(client)
        result = {}
        for g in FIELDS:
            payload = await asyncio.wait_for(client.read_gatt_char(UUID[g]), 10)
            result.update(decode(g, payload))
        return result

    def guard(self):
        if self.closed or not self.enabled():
            raise Rejected("read_only")

    async def change(self, key, value):
        async with self.lock:
            self.guard()
            started = False
            try:
                async with self.session() as client:
                    before = await self.snapshot(client)
                    try:
                        packets, expected = plan(before, key, value)
                    except ValueError as exc:
                        raise Rejected("invalid_setting") from exc
                    if not packets:
                        return before, True
                    for i, (target, data) in enumerate(packets):
                        if i:
                            await asyncio.sleep(0.075)
                        self.guard()
                        started = True
                        await asyncio.wait_for(
                            client.write_gatt_char(UUID[target], data, response=True),
                            10,
                        )
                    after = await self.snapshot(client)
                    return after, all(after[k] == v for k, v in expected.items())
            except Exception as exc:
                if started:
                    # Even an unacknowledged packet may have reached the device.
                    return await self._read(), False
                if isinstance(exc, (Rejected, InvalidFrame)):
                    raise
                raise Offline() from exc

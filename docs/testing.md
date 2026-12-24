# Local tests and packaging

Run from the root of a clean checkout. Use a separate development environment. The tests use simulated values and anonymized heater readings and an in-memory Bluetooth transport. No filter, Home Assistant login or private captures are needed.

## Integration

Use Python 3.14 and install the pinned dependencies once with internet access.

```sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -v
```

Check for 23 passing tests with no skips. Connection loss and malformed data tests log expected errors. The Core test mocks discovery and the BLE connection, creates an isolated configuration and exercises the config flow, entities and write permission. The other tests cover the protocol, transport and translations. For a beta run, replace the Home Assistant pin in a separate environment and check dependencies against that beta.

The two-filter test uses two different Bluetooth addresses with identical last two bytes, verifies 42 entities, renames both devices and checks that a write only reaches the enabled filter.

## Dashboard card

Start a temporary server from the checkout on your computer.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [the card tests](http://127.0.0.1:8000/tests/card.html) locally. The browser imports the shipped JavaScript module and sends commands to a mock Home Assistant instance. Check for 171 passing checks, no failures and the final DONE marker. Stop the server with Ctrl+C.

## Build

Run `python3 build.py`. The three ZIP files under `dist/` contain the integration, card and both together. The combined archive uses the configuration directory as its root. The build takes runtime files from an explicit list. Documentation, tests and screenshots stay in the source tree.

## Hardware checks

Live checks covered reading two UltraMax BT filters and one Flow Heater BT, changing and restoring a disabled feeding timer on one filter, and switching the heater from °C to °F and back. Other writes were tested in simulation.

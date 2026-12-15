"""Isolated HA runtime. Never start discovery, adapters, networking or HA servers."""

import importlib.util
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from custom_components.aquael_bt import CONTROL, DOMAIN
from tests.fake import Fake


@unittest.skipUnless(importlib.util.find_spec("homeassistant"), "Requires HA Core")
class CoreTest(unittest.IsolatedAsyncioTestCase):
    async def test_config_and_entities(self):
        from homeassistant import bootstrap, config_entries, loader
        from homeassistant.components import bluetooth
        from homeassistant.core import HomeAssistant
        from homeassistant.exceptions import ServiceValidationError

        from custom_components.aquael_bt import coordinator

        fake = Fake()
        addr = "AA:BB:CC:00:11:22"
        adv = SimpleNamespace(
            name="",
            address=addr,
            service_uuids=["19b10000-98b5-11ed-a8fc-0242ac120002"],
        )
        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(
                bluetooth, "async_discovered_service_info", return_value=[adv]
            ),
            patch.object(
                bluetooth, "async_ble_device_from_address", return_value=adv
            ) as lookup,
            patch.object(coordinator, "establish_connection", fake.connect),
        ):
            hass = HomeAssistant(tmp)
            hass.config.skip_pip = True
            loader.async_setup(hass)
            hass.config_entries = config_entries.ConfigEntries(hass, {})
            await loader.async_get_custom_components(hass)
            await bootstrap.async_load_base_functionality(hass)
            hass.config.components.add("bluetooth")
            flow = hass.config_entries.flow
            discovery = await flow.async_init(
                DOMAIN, context={"source": "bluetooth"}, data=adv
            )
            self.assertEqual(discovery["step_id"], "bluetooth_confirm")
            self.assertEqual(fake.opened, 0)
            flow.async_abort(discovery["flow_id"])
            result = await flow.async_init(DOMAIN, context={"source": "user"})
            self.assertEqual(result["step_id"], "user")
            result = await flow.async_configure(
                result["flow_id"], {"address": addr.lower()}
            )
            self.assertEqual(result["type"], "create_entry", result)
            entry = result["result"]
            await hass.async_block_till_done()
            self.assertEqual(entry.state.value, "loaded")
            self.assertEqual(len(hass.states.async_all()), 21)
            from homeassistant.helpers.translation import async_get_translations

            for language, names in (
                ("sk", ('Konštantné prúdenie', 'Pulzné prúdenie', 'Plynulé vlnenie', 'Prerušované prúdenie')),
                ("en", ('Constant flow', 'Pulsed flow', 'Smooth waves', 'Intermittent flow')),
                ("cs", ('Konstantní proudění', 'Pulzní proudění', 'Plynulé vlnění', 'Přerušované proudění')),
                ("de", ('Konstante Strömung', 'Pulsierende Strömung', 'Sanfte Wellen', 'Intervallströmung')),
                ("fr", ('Flux constant', 'Flux pulsé', 'Ondulation douce', 'Flux intermittent')),
                ("pl", ('Stały przepływ', 'Przepływ pulsacyjny', 'Łagodne falowanie', 'Przepływ przerywany')),
                ("hu", ('Állandó áramlás', 'Pulzáló áramlás', 'Lágy hullámzás', 'Szakaszos áramlás')),
            ):
                labels = await async_get_translations(hass, language, "entity", {DOMAIN})
                for mode, name in zip(("straight", "square", "sine", "dashed"), names, strict=True):
                    self.assertEqual(labels[f"component.{DOMAIN}.entity.select.wave_mode.state.{mode}"], name)
            lookup.assert_called_with(hass, addr, connectable=True)
            again = await flow.async_init(
                DOMAIN, context={"source": "bluetooth"}, data=adv
            )
            self.assertEqual(again["reason"], "already_configured")
            with self.assertRaises(ServiceValidationError):
                await entry.runtime_data.change("timer_1", False)
            self.assertFalse(fake.writes)
            options = hass.config_entries.options
            form = await options.async_init(entry.entry_id)
            await options.async_configure(form["flow_id"], {CONTROL: True})
            await hass.async_block_till_done()
            self.assertFalse(fake.writes)
            await entry.runtime_data.change("timer_1", False)
            self.assertEqual(fake.writes, [("timer_flags", "00000100")])
            from homeassistant.helpers import entity_registry as er

            registry = er.async_get(hass)
            for platform, key, action, data, want in [
                (
                    "select",
                    "wave_mode",
                    "select_option",
                    {"option": "square"},
                    "square",
                ),
                ("number", "day_min", "set_value", {"value": 55}, "55.0"),
                ("time", "time_2", "set_value", {"time": "06:30:00"}, "06:30:00"),
                ("switch", "timer_4", "turn_on", {}, "on"),
            ]:
                entity_id = registry.async_get_entity_id(
                    platform, DOMAIN, f"{addr}_{key}"
                )
                self.assertIsNotNone(entity_id)
                await hass.services.async_call(
                    platform, action, {"entity_id": entity_id, **data}, blocking=True
                )
                self.assertEqual(hass.states.get(entity_id).state, want)
            fake.fail = 2
            await entry.runtime_data.async_refresh()
            self.assertTrue(
                all(s.state == "unavailable" for s in hass.states.async_all())
            )
            await entry.runtime_data.async_refresh()
            self.assertTrue(
                all(s.state != "unavailable" for s in hass.states.async_all())
            )
            self.assertTrue(await hass.config_entries.async_unload(entry.entry_id))
            self.assertEqual(fake.opened, fake.closed)
            self.assertEqual(len(fake.writes), 6)
            await hass.async_block_till_done()

"""Translation parity and stable keys for localised installations."""
import json
from pathlib import Path
import re
import unittest

from custom_components.aquael_bt.protocol import MODES, SWITCHES, CLOCKS, LIMITS


class Locales(unittest.TestCase):
    def test_complete_locales(self):
        def flatten(tree, prefix=''):
            result = {}
            for key, value in tree.items():
                field = prefix + '.' + key
                if isinstance(value, dict):
                    result.update(flatten(value, field))
                else:
                    self.assertTrue(value.strip(), field)
                    result[field] = sorted(re.findall(r'{[^}]+}', value))
            return result

        folder = Path(__file__).resolve().parents[1] / 'custom_components/aquael_bt'
        default = json.loads((folder / 'strings.json').read_text())
        for lang in ('fr', 'de', 'pl', 'hu', 'sk', 'en', 'cs'):
            with self.subTest(lang=lang):
                data = json.loads((folder / 'translations' / f'{lang}.json').read_text())
                self.assertEqual(flatten(default), flatten(data))
                if lang == 'en':
                    self.assertEqual(data, default)
                entities = data['entity']
                self.assertEqual(set(k for group in entities.values() for k in group),
                                 set(SWITCHES) | set(MODES) | set(CLOCKS) | set(LIMITS))
                for key, options in MODES.items():
                    labels = entities['select'][key]['state']
                    self.assertEqual(tuple(labels), tuple(options))
                    self.assertEqual(len(set(labels.values())), len(options))

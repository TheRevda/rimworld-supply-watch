"""Package contracts that can be checked without proprietary game assemblies."""
import re
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]

class ContentTests(unittest.TestCase):
    def language(self, name):
        root = ET.parse(ROOT / 'Mod/Languages' / name / 'Keyed/SupplyWatch.xml').getroot()
        self.assertEqual(len(root), len({node.tag for node in root}))
        return {node.tag: node.text or '' for node in root}

    def test_xml_is_well_formed(self):
        for path in (ROOT / 'Mod').rglob('*.xml'):
            with self.subTest(path=path):
                ET.parse(path)

    def test_translations_match_keys_and_placeholders(self):
        english, portuguese = self.language('English'), self.language('PortugueseBrazilian')
        self.assertEqual(english.keys(), portuguese.keys())
        for key in english:
            with self.subTest(key=key):
                self.assertTrue(portuguese[key].strip())
                self.assertEqual(re.findall(r'\{\d+\}', english[key]), re.findall(r'\{\d+\}', portuguese[key]))

    def test_resource_contract(self):
        root = ET.parse(ROOT / 'Mod/Defs/SupplyWatch.xml').getroot()
        resources = root.findall('SupplyWatch.ReserveDef')
        self.assertEqual(len(resources), 6)
        self.assertEqual(len({r.findtext('defName') for r in resources}), 6)
        keys = self.language('English')
        for resource in resources:
            self.assertIn(resource.findtext('labelKey'), keys)
            self.assertTrue(resource.findall('itemDefs/li'))
            self.assertLessEqual(0, int(resource.findtext('defaultTarget')))

    def test_literal_ui_keys_have_translations(self):
        keys = self.language('English')
        for path in (ROOT / 'Source/Game').glob('*.cs'):
            for key in re.findall(r'"(SW\.[A-Za-z.]+)"', path.read_text(encoding='utf-8-sig')):
                self.assertIn(key, keys, f'{path.name}: {key}')

    def test_only_own_assembly_is_distributed(self):
        self.assertEqual([p.name for p in (ROOT / 'Mod').rglob('*.dll')], ['SupplyWatch.dll'])
        about = ET.parse(ROOT / 'Mod/About/About.xml').getroot()
        self.assertEqual(about.findtext('packageId'), 'therevda.supplywatch')
        self.assertEqual([x.text for x in about.findall('supportedVersions/li')], ['1.6'])

if __name__ == '__main__':
    unittest.main()

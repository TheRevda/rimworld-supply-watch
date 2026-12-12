import json, struct, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ArtTests(unittest.TestCase):
    def glb(self):
        data=(ROOT/'Art/Exports/SupplyWatch_FieldCase.glb').read_bytes()
        magic,version,length=struct.unpack_from('<4sII',data)
        self.assertEqual((magic,version,length),(b'glTF',2,len(data)))
        n,kind=struct.unpack_from('<I4s',data,12); self.assertEqual(kind,b'JSON')
        return json.loads(data[20:20+n])
    def test_glb_is_self_contained_and_not_placeholder_geometry(self):
        glb=self.glb(); self.assertGreaterEqual(len(glb['meshes']),20)
        self.assertTrue(all('uri' not in b for b in glb['buffers']))
        triangles=sum(glb['accessors'][p['indices']]['count']//3 for m in glb['meshes'] for p in m['primitives'])
        self.assertGreater(triangles,2000); self.assertLess(triangles,25000)
        self.assertGreaterEqual(len(glb['materials']),5)
    def test_editable_source_and_uv_report(self):
        self.assertTrue((ROOT/'Art/Exports/SupplyWatch_FieldCase.blend').read_bytes().startswith(b'BLENDER'))
        report=json.loads((ROOT/'Art/Exports/model-report.json').read_text())
        self.assertTrue(report['uv_mapped']); self.assertEqual(report['units'],'meters')
        self.assertAlmostEqual(report['nominal_width_m'],.605)
    def test_all_turntable_views_are_present(self):
        for i in range(12):
            data=(ROOT/f'Demo/assets/case_{i:02}.png').read_bytes()
            self.assertEqual(data[:8],b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack_from('>II',data,16),(440,360))

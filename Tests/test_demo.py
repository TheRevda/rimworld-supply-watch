import unittest, sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Demo'))
from model import ReserveModel
class DemoTests(unittest.TestCase):
    def test_initial_shortage_and_delivery(self):
        m=ReserveModel(); self.assertTrue(m.low(1)); m.deliver(1,20); self.assertFalse(m.low(1)); self.assertEqual(m.history[1],[9])
    def test_disabled_target(self):
        m=ReserveModel(); m.stock[5]=0; self.assertFalse(m.low(5))
    def test_advance_is_bounded_and_keeps_48(self):
        m=ReserveModel()
        for _ in range(80): m.advance()
        self.assertTrue(all(len(h)==48 for h in m.history)); self.assertTrue(all(n>=0 for n in m.stock))
    def test_snapshot_roundtrip_is_independent(self):
        m=ReserveModel(); m.advance(); m.targets[0]=125; m.muted[1]=True
        n=ReserveModel.restore(json.loads(json.dumps(m.snapshot())))
        self.assertEqual(n.snapshot(),m.snapshot()); n.stock[0]=0; self.assertNotEqual(n.stock,m.stock)
    def test_rejects_malformed_state(self):
        for key,value in [('schema',3),('stock',[-1]*6),('targets',[False]*6),('history',[[]]*6),('hour',-1),('muted',[0]*6),('alerts',1)]:
            with self.subTest(key=key):
                d=ReserveModel().snapshot(); d[key]=value
                with self.assertRaises(ValueError): ReserveModel.restore(d)

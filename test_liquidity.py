import unittest
from liquidity_risk import LCR, components
from risk_engine import Bank,metrics
class LiquidityTests(unittest.TestCase):
    def test_inflow_cap(self): self.assertEqual(LCR(50,100,90).ratio,200)
    def test_gap(self): self.assertEqual(LCR(20,100,10).gap,70)
    def test_zero(self): self.assertIsNone(LCR(10,0,0).ratio)
    def test_negative(self):
        with self.assertRaises(ValueError): LCR(-1,1,1)
    def test_balance(self):
        r=metrics(Bank()); self.assertGreater(r['hqla_all'],r['hqla_fx']); self.assertAlmostEqual(r['nsfr'],100*r['asf']/r['rsf'])
    def test_stress(self):
        a=(300,600,1000,675,1450,720,100,300,45,100,100)
        self.assertLess(components(*a,stress=.2)['lcr_all'],components(*a)['lcr_all'])

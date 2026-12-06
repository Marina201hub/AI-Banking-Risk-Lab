import unittest
from recovery_planning import Plan,Measure,STANDARD,zone,assess,compare
from risk_engine import simulate,SCENARIOS
class TestRecovery(unittest.TestCase):
    def test_schedule(self):
        self.assertEqual(tuple(round(x,8) for x in STANDARD.at(1)),(120,0,3.9,0));self.assertEqual(tuple(round(x,8) for x in STANDARD.at(2)),(0,150,3.9,2))
    def test_invalid(self):
        with self.assertRaises(ValueError): Measure(0)
        with self.assertRaises(ValueError): Plan((Measure(1,savings=10),))
    def test_legacy(self):
        s=SCENARIOS['Combined']; self.assertEqual(simulate(s,True),simulate(s,plan=STANDARD))
    def test_empty(self):
        s=SCENARIOS['Combined']; self.assertEqual(simulate(s),simulate(s,plan=Plan()))
    def test_threshold(self):
        self.assertEqual([zone(x,100,120) for x in (99,100,120,None)],['Red','Yellow','Green','Unknown'])
    def test_compare(self):
        s=SCENARIOS['Combined'];a=simulate(s);b=simulate(s,plan=STANDARD);r=compare(a,b)
        self.assertEqual(len(r),5);self.assertAlmostEqual(r[-1]['capital_uplift'],b[-1]['capital']-a[-1]['capital']);self.assertEqual(r[0]['capital_uplift'],0)
    def test_injection(self):
        s=SCENARIOS['Baseline'];a=simulate(s);b=simulate(s,plan=Plan((Measure(4,injection=100),)))
        self.assertAlmostEqual(b[-1]['capital']-a[-1]['capital'],100)

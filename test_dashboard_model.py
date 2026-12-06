import unittest
from dashboard_model import calculate, indicators, rate_analysis
from recovery_planning import STANDARD, Plan
class DashboardTests(unittest.TestCase):
    def test_default_paths(self):
        for n in ('Baseline','Idiosyncratic','Market-wide','Combined'):
            b,a,l=calculate(n,STANDARD)
            self.assertEqual(len(a),5); self.assertEqual(len(l),100)
            self.assertEqual(len(indicators(a)),5)
    def test_empty_plan(self):
        b,a,_=calculate('Combined',Plan()); self.assertEqual(a,b)
    def test_custom_fx(self):
        b,_,_=calculate('Combined',Plan(),.2); self.assertAlmostEqual(b[-1]['usd'],54)
    def test_irrbb(self):
        g,r=rate_analysis(0); self.assertEqual(len(r),6)
        self.assertTrue(all(abs(x['delta_eve'])<1e-8 for x in r))
if __name__=='__main__': unittest.main()

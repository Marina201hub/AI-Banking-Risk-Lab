import unittest
from irrbb import *
from risk_engine import Bank, SCENARIOS, simulate
class TestIRRBB(unittest.TestCase):
    def test_gap(self):
        ps=positions(Bank()); self.assertAlmostEqual(sum(r['gap'] for r in gap_rows(ps)),sum(p.amount for p in ps))
    def test_zero(self):
        ps=positions(Bank()); self.assertTrue(all(r['delta_eve']==0 and r['delta_nii']==0 for r in evaluate(ps,0)))
    def test_fixed_asset(self):
        p=[Position('UAH',100,2,2,.1)]; self.assertLess(eve(p,'Parallel up',400),eve(p)); self.assertEqual(delta_nii(p),0)
    def test_quarter_sum(self):
        ps=positions(Bank()); self.assertAlmostEqual(sum(delta_nii(ps,start=q/4,end=(q+1)/4) for q in range(4)),delta_nii(ps))
    def test_parallel_symmetry(self):
        ps=positions(Bank()); self.assertAlmostEqual(delta_nii(ps,'Parallel up'),-delta_nii(ps,'Parallel down'))
    def test_integration(self):
        rows=simulate(SCENARIOS['Combined']);
        for a,b in zip(rows,rows[1:]):
            self.assertAlmostEqual(b['nii'],12+b['delta_nii']);self.assertAlmostEqual(b['equity']-a['equity'],b['pnl']+b['injection'])

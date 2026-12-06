import unittest
from risk_engine import Bank, SCENARIOS, simulate, metrics
class TestEngine(unittest.TestCase):
    def test_initial_balance(self):
        b=Bank(); self.assertAlmostEqual(b.assets,b.liabilities+b.equity)
    def test_paths(self):
        for s in SCENARIOS.values():
            for recovery in (False,True):
                p=simulate(s,recovery); self.assertEqual(len(p),5)
                for a,b in zip(p,p[1:]): self.assertAlmostEqual(b['equity']-a['equity'],b['pnl']+b['injection'])
    def test_fx(self):
        p=simulate(SCENARIOS['Combined'])
        self.assertAlmostEqual(p[1]['fx_pnl'],-45*.30/4)
    def test_recovery(self):
        s=SCENARIOS['Combined']; self.assertGreater(simulate(s,True)[-1]['capital'],simulate(s)[-1]['capital'])
    def test_no_shock(self):
        p=simulate(SCENARIOS['Baseline']); self.assertEqual(sum(r['credit_loss'] for r in p),0); self.assertEqual(p[-1]['usd'],45)
    def test_gap(self):
        for r in simulate(SCENARIOS['Combined']): self.assertAlmostEqual(r['capital_gap'],max(0,250-r['capital'],.1*r['rwa']-r['capital']))
if __name__=='__main__': unittest.main()

import unittest
from credit_portfolio import *
from credit_demo import run
class TestCredit(unittest.TestCase):
    def setUp(self): self.loans=generate()
    def test_totals(self):
        self.assertEqual(len(self.loans),100)
        self.assertAlmostEqual(sum(l.principal for l in self.loans if l.currency=='UAH'),1000)
        self.assertAlmostEqual(sum(l.principal for l in self.loans if l.currency=='USD'),15)
    def test_eur(self):
        rows=evaluate(generate(totals={'EUR':2}),usd=45,eur=50)
        self.assertAlmostEqual(sum(r['ead'] for r in rows),100)
    def test_bounds(self):
        for shock in SHOCKS.values():
            for r in evaluate(self.loans,shock,4,55,60):
                self.assertTrue(0<=r['ecl_proxy']<=r['ead']);self.assertTrue(0<=r['lgd']<=1)
    def test_defaults(self):
        for q in range(1,5): self.assertEqual(summarize(evaluate(self.loans,SHOCKS['Combined'],q))['forced_defaults'],2)
    def test_baseline(self): self.assertEqual(evaluate(self.loans),evaluate(self.loans,quarter=4))
    def test_integration(self):
        rows,_=run()
        for a,b in zip(rows,rows[1:]):
            if b['quarter']:
                self.assertAlmostEqual(b['credit_loss'],b['ecl']-a['ecl'])
                self.assertAlmostEqual(b['equity']-a['equity'],b['pnl']+b['injection'])
    def test_severity(self):
        self.assertGreater(summarize(evaluate(self.loans,SHOCKS['Combined'],4))['ecl'],summarize(evaluate(self.loans))['ecl'])
if __name__=='__main__': unittest.main()

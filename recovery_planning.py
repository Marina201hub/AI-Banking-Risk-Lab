"""Synthetic recovery planning; amounts UAH millions; not regulatory ORC."""
from dataclasses import dataclass
from math import isfinite
import csv

@dataclass(frozen=True)
class Measure:
    quarter: int
    funding: float = 0
    injection: float = 0
    savings: float = 0  # recurring quarterly operating expense reduction
    def __post_init__(self):
        if self.quarter not in (1,2,3,4) or any(not isfinite(x) or x<0 for x in (self.funding,self.injection,self.savings)):
            raise ValueError('Invalid recovery measure')

@dataclass(frozen=True)
class Plan:
    measures: tuple = ()
    funding_rate: float = .13
    def __post_init__(self):
        if not isfinite(self.funding_rate) or self.funding_rate<0: raise ValueError('Invalid funding rate')
        if sum(m.savings for m in self.measures)>9: raise ValueError('Savings exceed baseline quarterly costs')
    def at(self,q):
        return (sum(m.funding for m in self.measures if m.quarter==q),
                sum(m.injection for m in self.measures if m.quarter==q),
                sum(m.funding for m in self.measures if m.quarter<=q)*self.funding_rate/4,
                sum(m.savings for m in self.measures if m.quarter<=q))

STANDARD=Plan((Measure(1,funding=120),Measure(2,injection=150,savings=2)))
# Illustrative thresholds, not supervisory requirements. Values in percent except capital.
LIMITS={'capital':(250,300),'car':(10,13),'lcr_all':(100,120),'lcr_fx':(100,120),'nsfr':(100,115)}

def zone(value,red,yellow):
    if value is None or not isfinite(value): return 'Unknown'
    return 'Red' if value<red else 'Yellow' if value<yellow else 'Green'

def assess(row):
    result={k+'_zone':zone(row.get(k),*v) for k,v in LIMITS.items()}
    states=list(result.values())
    result['overall_zone']=next((s for s in ('Red','Unknown','Yellow','Green') if s in states),'Unknown')
    result['all_minima_met']=all(s in ('Yellow','Green') for s in states)
    return result

def compare(before,after):
    if [r['quarter'] for r in before]!=[r['quarter'] for r in after]: raise ValueError('Unaligned paths')
    rows=[]
    for b,a in zip(before,after):
        rows.append(dict(quarter=a['quarter'],capital_before=b['capital'],capital_after=a['capital'],capital_uplift=a['capital']-b['capital'],car_uplift_pp=a['car']-b['car'],capital_gap=a['capital_gap'],lcr_gap_all=a['lcr_gap_all'],lcr_gap_fx=a['lcr_gap_fx'],stable_funding_gap=a['stable_funding_gap'],**assess(a)))
    return rows

def run():
    from risk_engine import Bank,SCENARIOS,simulate
    from credit_portfolio import generate,evaluate,summarize,SHOCKS
    bank=Bank(); loans=generate(usd=bank.usd,eur=bank.eur); rows=[]; summary=[]
    for name,s in SCENARIOS.items():
        def model(q,usd,eur): return summarize(evaluate(loans,SHOCKS[name],q,usd,eur,bank.usd,bank.eur))
        before=simulate(s,initial=bank,credit_model=model)
        after=simulate(s,initial=bank,credit_model=model,plan=STANDARD if name!='Baseline' else Plan())
        path=compare(before,after); rows.extend(dict(scenario=name,**r) for r in path)
        last=path[-1]
        summary.append(dict(scenario=name,**last,first_red_quarter=next((r['quarter'] for r in path if r['overall_zone']=='Red'),None),all_quarters_met=all(r['all_minima_met'] for r in path),total_injection=sum(r['injection'] for r in after),total_funding=sum(r['funding'] for r in after)))
    for filename,data in [('recovery_paths.csv',rows),('recovery_summary.csv',summary)]:
        with open(filename,'w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
    return summary

if __name__=='__main__':
    for row in run(): print(row)

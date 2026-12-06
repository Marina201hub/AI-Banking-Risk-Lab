"""Synthetic corporate credit portfolio; educational proxies, not NBU/IFRS compliance."""
from dataclasses import dataclass
import random

# Invented class-to-PD mapping; NOT the official NBU 351 ranges.
PD = (.003,.006,.012,.025,.05,.10,.20,.35,.60,1.)
@dataclass(frozen=True)
class Loan:
    id: str
    sector: str
    currency: str
    principal: float  # millions in original currency
    grade: int
    stage: int
    collateral_uah: float
    years: int
    eir: float

@dataclass(frozen=True)
class Shock:
    migration: int = 0
    haircut: float = 0
    defaults: int = 0
    pd_multiplier: float = 1

SHOCKS = {'Baseline':Shock(), 'Idiosyncratic':Shock(1,.10,2,1.1),
          'Market-wide':Shock(2,.20,0,1.3), 'Combined':Shock(3,.30,2,1.5)}

def generate(seed=42, totals=None, usd=45, eur=49):
    """100 fictional corporate borrowers, one facility each. Optional EUR totals."""
    totals = {'UAH':1000,'USD':15} if totals is None else totals
    rates={'UAH':1,'USD':usd,'EUR':eur}
    currencies=[c for c,v in totals.items() if v>0]
    if not currencies or any(c not in rates or v<0 for c,v in totals.items()):
        raise ValueError('Invalid currency totals')
    rng=random.Random(seed); items=[]
    for i in range(100):
        c=currencies[i%len(currencies)]
        items.append((i,c,rng.uniform(.3,2.5)))
    sums={c:sum(w for _,cc,w in items if cc==c) for c in currencies}
    result=[]
    for i,c,w in items:
        p=totals[c]*w/sums[c]; grade=rng.choices(range(1,11),[5,10,20,25,20,10,5,3,1,1])[0]
        stage=3 if grade==10 else 2 if grade>=7 else 1
        result.append(Loan(f'DEMO-{i+1:03}',rng.choice(['Agriculture','Trade','Manufacturing','Services','Transport']),c,p,grade,stage,p*rates[c]*rng.uniform(.35,1.1),rng.randint(1,5),.12))
    return result

def evaluate(loans, shock=Shock(), quarter=0, usd=45, eur=49, base_usd=45, base_eur=49):
    """Conditional scenario ECL, constant EAD bullet loan approximation.
    Defaults of largest performing names occur in Q1 and persist. Migration
    and collateral shocks phase in. No new originations, cures or repayments.
    """
    if quarter not in range(5) or min(usd,eur,base_usd,base_eur)<=0 or not 0<=shock.haircut<=1 or shock.migration<0 or shock.defaults<0 or shock.pd_multiplier<1:
        raise ValueError('Invalid scenario inputs')
    rates={'UAH':1,'USD':usd,'EUR':eur}; base={'UAH':1,'USD':base_usd,'EUR':base_eur}
    forced={l.id for l in sorted((l for l in loans if l.stage!=3),key=lambda l:l.principal*base[l.currency],reverse=True)[:shock.defaults]} if quarter else set()
    rows=[]
    for l in loans:
        ead=l.principal*rates[l.currency]
        # Non-default migration stops at grade 9; default is explicit.
        grade=10 if l.stage==3 or l.id in forced else min(9,l.grade+shock.migration*quarter//4)
        stage=3 if grade==10 else 2 if l.stage==2 or grade-l.grade>=2 else 1
        pd=min(1,PD[grade-1]*(1+(shock.pd_multiplier-1)*quarter/4))
        collateral=l.collateral_uah*(1-shock.haircut*quarter/4)
        recovery=min(ead,collateral*.8)
        lgd=1-recovery/ead
        # Prudential-style proxy uses nominal eligible collateral recovery.
        cr=ead*pd*lgd
        # Scenario-conditional accounting proxy: discounted recovery, with
        # default timing distribution and constant principal until maturity.
        loss=ead-recovery/(1+l.eir)
        horizon=1 if stage==1 else l.years
        ecl=loss if stage==3 else sum((1-pd)**(t-1)*pd*loss/(1+l.eir)**t for t in range(1,horizon+1))
        rows.append(dict(id=l.id,sector=l.sector,currency=l.currency,grade=grade,stage=stage,ead=ead,pd=pd,lgd=lgd,collateral=collateral,cr_proxy=cr,ecl_proxy=ecl,forced_default=l.id in forced))
    return rows

def summarize(rows):
    gross=sum(r['ead'] for r in rows); npl=sum(r['ead'] for r in rows if r['stage']==3)
    ecl=sum(r['ecl_proxy'] for r in rows); cr=sum(r['cr_proxy'] for r in rows)
    return dict(gross=gross,npl=npl,npl_ratio=100*npl/gross if gross else 0,ecl=ecl,cr_proxy=cr,npl_coverage=100*sum(r['ecl_proxy'] for r in rows if r['stage']==3)/npl if npl else None,largest=max((r['ead'] for r in rows),default=0),forced_defaults=sum(r['forced_default'] for r in rows))

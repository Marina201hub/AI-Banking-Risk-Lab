"""Illustrative IRRBB model, amounts in UAH millions; not supervisory calibration."""
from dataclasses import dataclass
from math import exp

@dataclass(frozen=True)
class Position:
    currency: str
    amount: float  # signed UAH equivalent; liability negative
    repricing: float  # years to next repricing
    maturity: float  # contractual/assumed maturity in years
    coupon: float
    floating: bool = False
    beta: float = 1.0

BASE = {'UAH': .14, 'USD': .045}
SHAPES = ('Parallel up','Parallel down','Steepener','Flattener','Short up','Short down')

def positions(b):
    """Synthetic allocations; repricing and maturity are explicitly assumed."""
    out=[]
    def add(c,amount,shares):
        for fraction,r,m,coupon,floating,beta in shares:
            out.append(Position(c,amount*fraction,r,m,coupon,floating,beta))
    add('UAH',b.loans_uah,[(.4,.25,2,.18,True,1),(.6,2,2,.18,False,1)])
    add('USD',b.loans_usd*b.usd,[(.5,.25,3,.08,True,1),(.5,3,3,.08,False,1)])
    add('UAH',b.securities,[(.4,.5,.5,.15,False,1),(.6,3,3,.15,False,1)])
    add('UAH',-b.deposits_uah,[(.45,.08,1,.08,True,.5),(.35,.5,.5,.12,False,1),(.2,1.5,1.5,.13,False,1)])
    add('USD',-b.deposits_usd*b.usd,[(.5,.08,1,.015,True,.5),(.5,1,1,.035,False,1)])
    add('UAH',-b.wholesale,[(1,.25,.25,.13,False,1)])
    return out

def shock(shape,t,bp):
    a=bp/10000; short=exp(-t/4); long=1-short
    return {'Parallel up':a,'Parallel down':-a,'Steepener':a*(-.65*short+.9*long),'Flattener':a*(.8*short-.6*long),'Short up':a*short,'Short down':-a*short,'Baseline':0}[shape]

def gap_rows(ps):
    edges=(.25,.5,1,2,3,5,float('inf')); lo=-1
    rows=[]
    for hi in edges:
        for c in sorted({p.currency for p in ps}):
            a=sum(p.amount for p in ps if p.currency==c and lo<p.repricing<=hi and p.amount>0)
            l=-sum(p.amount for p in ps if p.currency==c and lo<p.repricing<=hi and p.amount<0)
            rows.append(dict(currency=c,bucket=f'{max(0,lo):g}-{hi:g}Y',rsa=a,rsl=l,gap=a-l))
        lo=hi
    return rows

def delta_nii(ps,shape='Parallel up',bp=400,start=0,end=1):
    """Constant balance, incremental interest after next repricing; no compounding."""
    if not 0<=start<=end<=1: raise ValueError('Invalid horizon')
    return sum(p.amount*p.beta*shock(shape,p.repricing,bp)*max(0,end-max(start,p.repricing)) for p in ps)

def cashflows(p):
    # For floating positions use effective repricing cash flows, not contractual principal twice.
    end=p.repricing if p.floating else p.maturity
    if end<=0: raise ValueError('Positive tenor required')
    t=0
    while t<end-1e-10:
        nxt=min(end,t+.25)
        yield nxt,p.amount*p.coupon*(nxt-t)+(p.amount if nxt==end else 0)
        t=nxt

def eve(ps,shape='Baseline',bp=0):
    return sum(cf*exp(-(BASE[p.currency]+shock(shape,t,bp))*t) for p in ps for t,cf in cashflows(p))

def evaluate(ps,bp=400):
    base=eve(ps)
    return [dict(shape=s,shock_bp=bp,delta_nii=delta_nii(ps,s,bp),base_eve=base,stressed_eve=eve(ps,s,bp),delta_eve=eve(ps,s,bp)-base) for s in SHAPES]

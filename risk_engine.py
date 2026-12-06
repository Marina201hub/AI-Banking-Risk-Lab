"""Educational synthetic bank stress engine. All amounts in UAH millions unless noted."""
from dataclasses import dataclass, replace
from datetime import date
import csv
from liquidity_risk import components
from irrbb import positions, delta_nii, eve
from recovery_planning import STANDARD, Plan

@dataclass(frozen=True)
class Bank:
    cash: float = 300
    securities: float = 600
    loans_uah: float = 1000
    loans_usd: float = 15 # USD millions
    other_assets: float = 100
    allowance: float = 45
    deposits_uah: float = 1450
    deposits_usd: float = 16 # USD millions
    wholesale: float = 100
    other_liabilities: float = 60
    usd: float = 45
    eur: float = 49
    capital_deduction: float = 30
    largest_exposure: float = 80
    npl: float = 100
    @property
    def assets(self): return self.cash+self.securities+self.loans_uah+self.loans_usd*self.usd+self.other_assets-self.allowance
    @property
    def liabilities(self): return self.deposits_uah+self.deposits_usd*self.usd+self.wholesale+self.other_liabilities
    @property
    def equity(self): return self.assets-self.liabilities
    @property
    def capital(self): return self.equity-self.capital_deduction
    @property
    def rwa(self): return self.loans_uah+self.loans_usd*self.usd-self.allowance+0.2*self.securities+self.other_assets+100

@dataclass(frozen=True)
class Scenario:
    fx: float; rate_bp: float; pd_add: float; lgd: float; runoff: float; wholesale_runoff: float; default_loss: float; property_loss: float

SCENARIOS={
 'Baseline':Scenario(0,0,0,.35,0,0,0,0),
 'Idiosyncratic':Scenario(.05,100,.02,.45,.20,.10,35,5),
 'Market-wide':Scenario(.20,400,.05,.55,.10,.25,0,10),
 'Combined':Scenario(.30,500,.08,.65,.25,.35,60,20)}

def metrics(b):
    # Illustrative liquidity proxies, not regulatory calculations.
    hqla=max(0,b.cash)+.85*b.securities
    outflow=.12*(b.deposits_uah+b.deposits_usd*b.usd)+.25*b.wholesale
    inflow=min(.05*(b.loans_uah+b.loans_usd*b.usd),.75*outflow)
    asf=max(0,b.equity)+.85*(b.deposits_uah+b.deposits_usd*b.usd)+.5*b.wholesale
    rsf=.85*max(0,b.loans_uah+b.loans_usd*b.usd-b.allowance)+.15*b.securities+b.other_assets
    required=max(250,.10*b.rwa)
    detail=components(b.cash,b.securities,b.loans_uah,b.loans_usd*b.usd,b.deposits_uah,b.deposits_usd*b.usd,b.wholesale,b.equity,b.allowance,b.other_assets,b.npl)
    return dict(**detail,assets=b.assets,liabilities=b.liabilities,equity=b.equity,capital=b.capital,rwa=b.rwa,car=100*b.capital/b.rwa,capital_gap=max(0,required-b.capital),lcr_proxy=100*hqla/(outflow-inflow),nsfr_proxy=100*asf/rsf,leverage_proxy=100*b.capital/b.assets,concentration_proxy=100*b.largest_exposure/b.capital if b.capital>0 else None,npl_proxy=100*b.npl/(b.loans_uah+b.loans_usd*b.usd),cash=b.cash,usd=b.usd,eur=b.eur)

def simulate(s, recovery=False, initial=Bank(), credit_model=None, plan=None):
    plan = plan if plan is not None else (STANDARD if recovery else Plan())
    if credit_model is not None:
        c=credit_model(0,initial.usd,initial.eur)
        initial=replace(initial,allowance=c["ecl"],npl=c["npl"],largest_exposure=c["largest"])
    b=initial; rows=[dict(quarter=0,**metrics(b),pnl=0,fx_pnl=0,credit_loss=0,nii=0,funding=0,injection=0,liquidity_gap=0,delta_nii=0,delta_eve=0)]
    for q in range(1,5):
        usd=initial.usd*(1+s.fx*q/4); eur=initial.eur*(1+s.fx*q/4)
        fx_pnl=(b.loans_usd-b.deposits_usd)*(usd-b.usd)
        # Default losses are incremental allowances on a separate synthetic cohort.
        performing=max(0,b.loans_uah+b.loans_usd*usd-b.npl-160)
        credit_loss=performing*s.pd_add*s.lgd/4+s.default_loss/4
        credit = credit_model(q,usd,eur) if credit_model is not None else None
        if credit is not None:
            credit_loss=credit["ecl"]-b.allowance
        property_loss=s.property_loss/4
        rate=s.rate_bp/10000
        # Incremental NII on opening-quarter balances; EVE is diagnostic only.
        ps=positions(b)
        dni=delta_nii(ps, "Parallel up", s.rate_bp, (q-1)/4, q/4)
        deve=eve(ps,"Parallel up",s.rate_bp)-eve(ps)
        nii=12+dni
        funding,injection,funding_cost,savings=plan.at(q)
        operating=9-savings
        cash_income=nii-operating-funding_cost
        out_u=initial.deposits_uah*s.runoff/4
        out_fx=initial.deposits_usd*s.runoff/4
        out_w=initial.wholesale*s.wholesale_runoff/4
        cash=b.cash+cash_income+funding+injection-out_u-out_fx*usd-out_w
        securities=b.securities
        # Liquidate securities at book value to meet withdrawals, then record unmet cash need.
        sale=min(securities,max(0,-cash)); cash+=sale; securities-=sale
        gap=max(0,-cash)
        if gap: raise ValueError('Unfunded cash shortfall: scenario exceeds model funding capacity')
        n=replace(b,cash=cash,securities=securities,usd=usd,eur=eur,allowance=b.allowance+credit_loss,other_assets=b.other_assets-property_loss,deposits_uah=b.deposits_uah-out_u,deposits_usd=b.deposits_usd-out_fx,wholesale=b.wholesale-out_w+funding,npl=b.npl+performing*s.pd_add/4+(80/4 if s.default_loss else 0))
        if credit is not None:
            n=replace(n,npl=credit["npl"],largest_exposure=credit["largest"])
        pnl=fx_pnl-credit_loss-property_loss+cash_income
        if abs(n.equity-b.equity-pnl-injection)>1e-7: raise AssertionError('Equity bridge failed')
        rows.append(dict(quarter=q,**metrics(n),pnl=pnl,fx_pnl=fx_pnl,credit_loss=credit_loss,nii=nii,funding=funding,injection=injection,liquidity_gap=gap,delta_nii=dni,delta_eve=deve)); b=n
    return rows

if __name__=='__main__':
    rows=[]
    for name,s in SCENARIOS.items():
        for recovery in ([False] if name=='Baseline' else [False,True]):
            path=simulate(s,recovery)
            rows.extend(dict(scenario=name,recovery=recovery,**r) for r in path)
            r=path[-1]; print(name,recovery,round(r['capital'],2),round(r['car'],2),round(r['lcr_proxy'],2),round(r['nsfr_proxy'],2))
    with open('example_results.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys()); writer.writeheader();writer.writerows(rows)

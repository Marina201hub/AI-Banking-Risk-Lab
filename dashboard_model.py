"""Dashboard adapter for the v0.6 synthetic research engine."""
from dataclasses import replace
from risk_engine import Bank, SCENARIOS, simulate
from credit_portfolio import generate, evaluate, summarize, SHOCKS
from recovery_planning import Plan, assess
from irrbb import positions, gap_rows, evaluate as rate_evaluate

def calculate(name, plan, fx=None, rate_bp=None, runoff=None):
    bank=Bank(); loans=generate(usd=bank.usd,eur=bank.eur)
    s=SCENARIOS[name]
    if name!='Baseline':
        s=replace(s,fx=s.fx if fx is None else fx,rate_bp=s.rate_bp if rate_bp is None else rate_bp,runoff=s.runoff if runoff is None else runoff)
    def credit(q,usd,eur):
        return summarize(evaluate(loans,SHOCKS[name],q,usd,eur,bank.usd,bank.eur))
    before=simulate(s,initial=bank,credit_model=credit)
    after=simulate(s,initial=bank,credit_model=credit,plan=plan if name!='Baseline' else Plan())
    details=evaluate(loans,SHOCKS[name],4,before[-1]['usd'],before[-1]['eur'],bank.usd,bank.eur)
    return before,after,details

def indicators(path):
    return [dict(quarter=r['quarter'],**assess(r)) for r in path]

def rate_analysis(bp):
    ps=positions(Bank())
    return gap_rows(ps),rate_evaluate(ps,bp)

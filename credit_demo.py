"""Run from repository root: python credit_demo.py"""
import csv
from credit_portfolio import generate,evaluate,summarize,SHOCKS
from risk_engine import Bank,SCENARIOS,simulate

def run():
    bank=Bank(); loans=generate(usd=bank.usd,eur=bank.eur); out=[]; detail=[]
    for name,shock in SHOCKS.items():
        def model(q,usd,eur):
            return summarize(evaluate(loans,shock,q,usd,eur,bank.usd,bank.eur))
        for recovery in ([False] if name=='Baseline' else [False,True]):
            for row in simulate(SCENARIOS[name],recovery,bank,credit_model=model):
                c=model(row['quarter'],row['usd'],row['eur'])
                out.append(dict(scenario=name,recovery=recovery,**row,**c))
        for r in evaluate(loans,shock,4,bank.usd*(1+SCENARIOS[name].fx),bank.eur*(1+SCENARIOS[name].fx)):
            detail.append(dict(scenario=name,**r))
    return out,detail

if __name__=='__main__':
    out,detail=run()
    for name,rows in [('credit_results.csv',out),('credit_exposures.csv',detail)]:
        with open(name,'w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    for r in out:
        if r['quarter']==4: print(r['scenario'],r['recovery'],*(round(r[k],2) for k in ['ecl','cr_proxy','npl_ratio','capital','car']))

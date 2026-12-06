"""Educational liquidity components; amounts in UAH millions. Not regulatory returns."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class LCR:
    hqla: float
    outflows: float
    inflows: float
    def __post_init__(self):
        if any(not isfinite(x) or x < 0 for x in (self.hqla,self.outflows,self.inflows)):
            raise ValueError('Components must be finite and nonnegative')
    @property
    def net(self): return self.outflows-min(self.inflows,.75*self.outflows)
    @property
    def ratio(self): return 100*self.hqla/self.net if self.net else None
    @property
    def gap(self): return max(0,self.net-self.hqla)

def components(cash,securities,loans_uah,loans_fx,deposits_uah,deposits_fx,wholesale,equity,allowance,other_assets,npl,stress=0):
    """Synthetic currency allocation and illustrative weights; no FX transfer assumed."""
    fx_cash=.25*cash; fx_sec=.15*securities
    performing=max(0,loans_uah+loans_fx-npl)
    fx_share=loans_fx/(loans_uah+loans_fx) if loans_uah+loans_fx else 0
    fx=LCR(fx_cash+.85*fx_sec,deposits_fx*(.20+stress),.05*performing*fx_share)
    local=LCR(cash-fx_cash+.85*(securities-fx_sec),deposits_uah*(.12+stress)+.25*wholesale,.05*performing*(1-fx_share))
    total=LCR(local.hqla+fx.hqla,local.outflows+fx.outflows,local.inflows+fx.inflows)
    asf=max(0,equity)+.85*deposits_uah+.70*deposits_fx+.5*wholesale
    rsf=.85*max(0,loans_uah+loans_fx-allowance)+.15*securities+other_assets
    return dict(lcr_all=total.ratio,lcr_fx=fx.ratio,lcr_uah=local.ratio,hqla_all=total.hqla,hqla_fx=fx.hqla,outflows_all=total.outflows,inflows_all=total.inflows,net_outflows_all=total.net,net_outflows_fx=fx.net,lcr_gap_all=total.gap,lcr_gap_fx=fx.gap,asf=asf,rsf=rsf,nsfr=100*asf/rsf if rsf else None,stable_funding_gap=max(0,rsf-asf))

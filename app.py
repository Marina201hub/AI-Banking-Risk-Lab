"""Streamlit interface for AI Banking Risk Lab."""
import streamlit as st
import pandas as pd
import plotly.express as px
from dashboard_model import calculate, indicators, rate_analysis
from risk_engine import SCENARIOS
from recovery_planning import Plan, Measure, LIMITS

st.set_page_config(page_title='AI Banking Risk Lab',page_icon='🏦',layout='wide')
st.title('AI Banking Risk Lab')
st.caption('Integrated stress testing & recovery planning | v0.7.0 | Synthetic Demo Bank')
st.info('Research prototype. All inputs are synthetic; ratios and thresholds are illustrative, not certified regulatory calculations or a real bank forecast.')
with st.sidebar:
    st.header('Scenario controls')
    name=st.selectbox('Stress scenario',list(SCENARIOS),index=3)
    s=SCENARIOS[name]
    fx=st.slider('FX depreciation (%)',0,60,int(s.fx*100),disabled=name=='Baseline',key='fx_'+name)
    bp=st.slider('Interest rate shock (bp)',0,1000,int(s.rate_bp),50,disabled=name=='Baseline',key='bp_'+name)
    runoff=st.slider('Customer deposit runoff (%)',0,50,int(s.runoff*100),disabled=name=='Baseline',key='runoff_'+name)
    st.caption('Credit migration, collateral haircuts and wholesale runoff retain the selected scenario defaults.')
    st.header('Recovery actions')
    fund=st.number_input('UAH funding (million)',0.0,2000.0,120.0,10.0)
    fq=st.selectbox('Funding quarter',[1,2,3,4])
    cost=st.number_input('Funding rate (%)',0.0,50.0,13.0)
    inject=st.number_input('Capital injection (million UAH)',0.0,2000.0,150.0,10.0)
    iq=st.selectbox('Injection quarter',[1,2,3,4],index=1)
    save=st.number_input('Quarterly operating savings (million)',0.0,9.0,2.0,.5)
    sq=st.selectbox('Savings start quarter',[1,2,3,4],index=1)
    rate_bp=st.slider('Standalone IRRBB shock (bp)',0,1000,400,50)
plan=Plan((Measure(fq,funding=fund),Measure(iq,injection=inject),Measure(sq,savings=save)),cost/100)
try:
    before,after,loans=calculate(name,plan,fx/100,bp,runoff/100)
except (ValueError,ArithmeticError) as e:
    st.error(f'Simulation cannot complete: {e}. Reduce stress or revise recovery actions. No results have been fabricated.')
    st.stop()
a=pd.DataFrame(after); b=pd.DataFrame(before)
paths=pd.concat([b.assign(path='Without measures'),a.assign(path='With measures')],ignore_index=True)
end=after[-1]; base=before[-1]
for col,(k,label) in zip(st.columns(5), [('capital','Capital, UAH m'),('car','CAR, %'),('lcr_all','LCR all, %'),('lcr_fx','LCR FX, %'),('nsfr','NSFR, %')]):
    v=end[k]; old=base[k]
    col.metric(label,'N/A' if v is None else f'{v:,.2f}',None if v is None or old is None else f'{v-old:+,.2f}'+(' pp' if k!='capital' else ''))
st.caption('Terminal values with measures; changes versus the same scenario without measures. Baseline ignores recovery actions.')
def chart(k,label,threshold=None):
    fig=px.line(paths,x='quarter',y=k,color='path',markers=True,labels={'quarter':'Quarter','path':'Path',k:label},template='plotly_white')
    fig.update_xaxes(dtick=1)
    if threshold is not None: fig.add_hline(y=threshold,line_dash='dash',annotation_text='Illustrative minimum')
    st.plotly_chart(fig,use_container_width=True)

tabs=st.tabs(['Overview','Credit risk','Liquidity','IRRBB','Recovery','Data & methodology'])
with tabs[0]:
    left,right=st.columns(2)
    with left: chart('capital','Regulatory capital proxy (UAH m)',250)
    with right: chart('car','CAR (%)',10)
    left,right=st.columns(2)
    with left: chart('pnl','Quarterly P&L (UAH m)')
    with right: chart('usd','USD/UAH scenario rate')
    st.caption('EUR is a scenario rate only: the integrated balance has no separate EUR exposure.')
with tabs[1]:
    df=pd.DataFrame(loans)
    st.write('Terminal conditional credit results — identical credit assumptions on both recovery paths.')
    x,y=st.columns(2)
    x.metric('ECL proxy (UAH m)',f"{df.ecl_proxy.sum():,.2f}")
    y.metric('CR proxy (UAH m)',f"{df.cr_proxy.sum():,.2f}")
    st.plotly_chart(px.bar(df.groupby('sector',as_index=False)[['ead','ecl_proxy']].sum(),x='sector',y=['ead','ecl_proxy'],barmode='group',labels={'value':'UAH m'}),use_container_width=True)
    chart('npl_proxy','Stage 3 share proxy (%)')
    st.dataframe(df,use_container_width=True,hide_index=True)
with tabs[2]:
    for k,label in [('lcr_all','All-currency LCR (%)'),('lcr_fx','FX LCR (%)'),('nsfr','NSFR (%)')]: chart(k,label,100)
    st.dataframe(a[['quarter','hqla_all','hqla_fx','net_outflows_all','net_outflows_fx','asf','rsf']],hide_index=True,use_container_width=True)
with tabs[3]:
    gap,rates=rate_analysis(rate_bp)
    g=pd.DataFrame(gap); r=pd.DataFrame(rates)
    st.caption('Standalone IRRBB uses initial synthetic gross positions and assumed repricing buckets; not the evolving stressed balance.')
    st.plotly_chart(px.bar(g,x='bucket',y='gap',color='currency',barmode='group',labels={'gap':'GAP (UAH m)'}),use_container_width=True)
    st.plotly_chart(px.bar(r,x='shape',y=['delta_nii','delta_eve'],barmode='group',labels={'value':'Sensitivity (UAH m)'}),use_container_width=True)
    st.dataframe(r,hide_index=True,use_container_width=True)
with tabs[4]:
    zones=pd.DataFrame(indicators(after))
    first=next((z['quarter'] for z in indicators(after) if z['overall_zone']=='Red'),None)
    st.write('First red quarter (including T0): '+('None' if first is None else str(first)))
    st.dataframe(zones,hide_index=True,use_container_width=True)
    for k,label in [('capital_gap','Capital gap'),('lcr_gap_fx','FX liquidity gap'),('lcr_gap_all','All-currency liquidity gap'),('stable_funding_gap','Stable funding gap')]: chart(k,label+' (UAH m)')
    st.caption('Gaps are distinct and must not be added mechanically. Recovery actions are not feasibility-tested; no regulatory overall recovery capacity is claimed.')
with tabs[5]:
    st.dataframe(paths,hide_index=True,use_container_width=True)
    st.download_button('Download quarterly results (CSV)',paths.to_csv(index=False).encode(),'stress_paths.csv','text/csv')
    st.download_button('Download synthetic credit exposures (CSV)',pd.DataFrame(loans).to_csv(index=False).encode(),'credit_exposures.csv','text/csv')
    st.write('Model limitations: no live public data import, no full NBU/IFRS calibration, no FX funding instrument, no contractual funding maturity, no probability-weighted ECL. See repository documentation.')

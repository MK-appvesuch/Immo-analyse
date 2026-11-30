import streamlit as st
import numpy as np
import pandas as pd
import numpy_financial as npf

st.set_page_config(page_title="Institutional Real Estate Analyzer", layout="wide")
st.title("🏢 Institutional Real Estate Analyzer")

with st.sidebar:
    investment=st.number_input('Gesamtinvestition (€)',value=10000000)
    equity=st.number_input('Eigenkapital (€)',value=3000000)
    debt=st.number_input('Fremdkapital (€)',value=7000000)
    annual_noi=st.number_input('NOI p.a. (€)',value=650000)
    exit_value=st.number_input('Exit Value (€)',value=15000000)
    interest=st.slider('Zins (%)',0.0,10.0,4.0)/100
    base_sale_price=st.number_input('Verkaufspreis €/m²',value=5500)
    build_months=st.number_input('Bauzeit (Monate)',value=24)

st.subheader('Monte-Carlo-Simulation')
iterations=st.slider('Simulationen',1000,20000,10000,1000)

profits=[]
durations=[]
irrs=[]
for _ in range(iterations):
    cost_factor=np.random.normal(1.0,0.08)
    sale_factor=np.random.normal(1.0,0.12)
    exit_factor=np.random.normal(1.0,0.10)
    rate_factor=max(np.random.normal(interest,0.01),0)
    duration=max(np.random.normal(build_months,4),12)

    delay_cost=((duration-build_months)/12)*debt*rate_factor
    sales_value=exit_value*sale_factor
    exit_sim=sales_value*exit_factor
    costs=investment*cost_factor+delay_cost

    yearly=max(annual_noi-(debt*rate_factor),0)
    profit=exit_sim-costs+yearly*10

    cf=[-equity]+[yearly]*9+[yearly+exit_sim]
    try:
        irr=npf.irr(cf)
    except:
        irr=0

    profits.append(profit)
    durations.append(duration)
    irrs.append(irr)

loss_prob=float(np.mean(np.array(profits)<0))
avg_profit=float(np.mean(profits))
avg_irr=float(np.mean(irrs))
p5=float(np.percentile(profits,5))

c1,c2,c3,c4=st.columns(4)
c1.metric('Erwarteter Gewinn',f'{avg_profit:,.0f} €')
c2.metric('Ø IRR',f'{avg_irr:.1%}')
c3.metric('Verlustwahrscheinlichkeit',f'{loss_prob:.1%}')
c4.metric('5%-Worst Case',f'{p5:,.0f} €')

st.subheader('Einflussgrößen')
st.write('Berücksichtigt werden Baukosten, Verkaufspreise, Zinsen, Exit-Wert und Bauzeitverzögerungen.')

st.bar_chart(pd.DataFrame({'Gewinn':profits[:500]}))

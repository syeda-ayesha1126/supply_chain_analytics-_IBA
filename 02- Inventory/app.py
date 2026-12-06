from pathlib import Path
import pandas as pd
import plotly.express as px

px.defaults.color_discrete_sequence = [
    "#702082",
    "#319B42",
    "#E52232",
    "#A855C7",
    "#83C341",
    "#F07885",
    "#351442"
]

import streamlit as st

st.set_page_config(page_title='Chili Mili | Inventory Analytics', layout='wide')

st.markdown("""
<style>
[data-testid="stMetric"] {
    background-color: #F8F2FA;
    border: 1px solid #E4D3EB;
    border-left: 5px solid #702082;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 3px 8px rgba(112,32,130,0.08);
}

[data-testid="stMetricValue"] {
    color: #702082;
    font-weight: 700;
    font-size: 28px;
}

[data-testid="stMetricLabel"] {
    color: #351442;
    font-weight: 600;
}

h1 {
    color: #702082 !important;
}

h2, h3 {
    color: #319B42 !important;
}

.block-container {
    padding-top: 2.5rem;
}
</style>
""", unsafe_allow_html=True)

ROOT=Path(__file__).resolve().parent
@st.cache_data
def load(name):
    # CSVs live in the sub-folders (01-Inventory, 03_Policy, 05_Documentation)
    for folder in ['01-Inventory','03_Policy','05_Documentation','02_Analytics','.']:
        path=ROOT/folder/f'{name}.csv'
        if path.exists(): return pd.read_csv(path)
    raise FileNotFoundError(f'{name}.csv not found in {ROOT}')
def ratio(a,b): return a/b if b else float('nan')
def pct(x): return f'{x:.2%}' if pd.notna(x) else 'N/A'
def num(x): return f'{x:,.2f}' if pd.notna(x) else 'N/A'
def money(x): return 'PKR '+num(x)
def chart(fig):
    fig.update_layout(margin=dict(l=10,r=10,t=45,b=10),legend_title_text='')
    st.plotly_chart(fig,width='stretch')
def metrics(items):
    for col,(label,value) in zip(st.columns(len(items)),items): col.metric(label,value)
def table(df): st.dataframe(df,hide_index=True,width='stretch')

f=load('dashboard_fact'); f['date']=pd.to_datetime(f.date)
a=load('abc_xyz'); p=load('production_daily'); p['date']=pd.to_datetime(p.date)
e=load('exceptions'); e['date']=pd.to_datetime(e.date)
o=load('replenishment_orders'); o['order_date']=pd.to_datetime(o.order_date); o['actual_receipt_date']=pd.to_datetime(o.actual_receipt_date,errors='coerce')
s=load('scenario_summary'); detail=load('scenario_detail'); slow=load('slow_mover_screen')
st.title('Ismail Industries | CandyLand Chili Mili')
st.caption('Illustrative model built from public information and synthetic data. Not company internal data.')
page=st.sidebar.radio('Management view',['Inventory Manager','COO','CEO'])
if page!='CEO':
    sku=st.sidebar.selectbox('SKU',sorted(f.sku.unique()),index=sorted(f.sku.unique()).index('FG-CM-018'))
    locations=sorted(f.loc[f.sku.eq(sku),'location'].unique())
    sites=st.sidebar.multiselect('Location',locations,default=locations if page=='COO' else locations[:1])
    dates=st.sidebar.date_input('Date range',(f.date.min().date(),f.date.max().date()),min_value=f.date.min().date(),max_value=f.date.max().date())
    if not sites or len(dates)!=2: st.info('Select locations and both dates.'); st.stop()
    start,end=map(pd.Timestamp,dates)
    d=f[f.sku.eq(sku)&f.location.isin(sites)&f.date.between(start,end)].copy()
    if d.empty: st.warning('No records for selection.'); st.stop()
    u=d.uom.iloc[0]; policy=a[a.SKU.eq(sku)&a.Location.isin(sites)]
    exc=e[e.sku.eq(sku)&e.location.isin(sites)&e.date.between(start,end)]
    orders=o[o.sku.eq(sku)&o.location.isin(sites)&o.actual_receipt_date.between(start,end)]
    metrics([('Fill rate',pct(ratio(d.fulfilled_demand.sum(),d.gross_demand.sum()))),('Stockout observation rate',pct(d.stockout_flag.mean())),(f'Unfulfilled demand ({u})',num(d.lost_sales.sum())),('Completed receipts',str(len(orders)))])
    monthly=d.assign(month=d.date.dt.to_period('M').astype(str)).groupby(['month','location'],as_index=False)[['gross_demand','fulfilled_demand','lost_sales']].sum()
    monthly['fill_rate']=monthly.fulfilled_demand/monthly.gross_demand.replace(0,float('nan'))
    chart(px.line(monthly,x='month',y='fill_rate',color='location',markers=True,title='Monthly fill rate by site').update_yaxes(tickformat='.0%'))
    if page=='Inventory Manager':
        st.header('Inventory position and replenishment')
        latest=d.sort_values('date').groupby('location').tail(1).merge(policy[['Location','Calculated ROP','Safety stock','Lot adjusted EOQ','Class','Action']],left_on='location',right_on='Location',how='left')
        latest['Reorder alert']=latest.inventory_position.le(latest['Calculated ROP']).map({True:'Review order',False:'Above trigger'})
        table(latest[['location','date','closing_stock','inventory_position','Calculated ROP','Safety stock','Lot adjusted EOQ','Class','Reorder alert','Action']])
        st.caption(f'Quantities in {u}. Policy parameters are full-history estimates, not recalculated by date filter; alerts are illustrative, not a historical backtest.')
        chart(px.line(d,x='date',y='closing_stock',color='location',title=f'Daily closing stock ({u})'))
        st.subheader('Slow-moving / high-cover screening (full history)'); table(slow[slow.sku.eq(sku)&slow.location.isin(sites)][['location','issues_last_90_days','Last stock','Days supply','no_movement_90d','high_cover_screen']])
        st.info('Recommendation: review items below their calculated trigger and investigate high-cover stock before placing orders. Aging flags are proxies, not lot-level expiry measurements.')
    else:
        st.header('Site operations and bottlenecks')
        site=d.groupby('location',as_index=False).agg(gross=('gross_demand','sum'),fulfilled=('fulfilled_demand','sum'),lost=('lost_sales','sum'),stockout_rate=('stockout_flag','mean'),average_stock=('closing_stock','mean'))
        site['fill_rate']=site.fulfilled/site.gross.replace(0,float('nan'))
        c1,c2=st.columns(2)
        with c1: chart(px.bar(site,x='location',y=['fulfilled','lost'],title=f'Demand fulfilment ({u})',barmode='stack'))
        with c2: chart(px.bar(site,x='location',y='stockout_rate',title='Stockout observation rate').update_yaxes(tickformat='.0%'))
        table(site)
        prod=p[p.date.between(start,end)] # plant-wide context, intentionally independent of SKU/site
        gap=(prod.planned_packs-prod.completed_packs).clip(lower=0)
        st.subheader('Plant production — HUB (all selections, date-filtered)')
        metrics([('Planned packs',num(prod.planned_packs.sum())),('Completed packs',num(prod.completed_packs.sum())),('Shortfall packs',num(gap.sum())),('Shortfall days',str(prod.loc[gap.gt(0),'date'].nunique()))])
        pm=prod.assign(month=prod.date.dt.to_period('M').astype(str)).groupby('month',as_index=False)[['planned_packs','completed_packs']].sum()
        chart(px.line(pm,x='month',y=['planned_packs','completed_packs'],title='Production plan vs actual (packs)'))
        st.subheader('Replenishment and capacity')
        metrics([('Mean actual lead time (days)',num(orders.actual_lead_time_days.mean())),('Partial receipts',str(int(orders.partial_delivery.sum())) if pd.api.types.is_numeric_dtype(orders.partial_delivery) else str(orders.partial_delivery.astype(str).str.lower().isin(['true','1','yes']).sum())),('Capacity exceedance observations',str(int(d.closing_stock.gt(d.capacity).sum())))])
        if not orders.empty: chart(px.box(orders,x='supplier',y='actual_lead_time_days',title='Actual lead-time distribution (days)'))
        st.info('Recommendation: prioritize low-fill-rate sites, investigate production shortfalls and supplier delays before escalating replenishment. Exception labels are synthetic indicators, not proven causal attribution.')
    st.subheader('Exception view')
    if exc.empty: st.caption('No recorded exceptions in selection.')
    else:
        chart(px.bar(exc.groupby('exception_type').size().reset_index(name='events'),x='events',y='exception_type',orientation='h',title='Recorded exception counts'))
        table(exc.sort_values('date',ascending=False))
else:
    st.header('Working capital and policy trade-offs')
    st.caption('Historical inventory snapshot (all SKU-location pairs, last available day); simulated scenarios use the existing policy backtest scope.')
    last=f.sort_values('date').groupby(['sku','location']).tail(1)
    avg_value=f.groupby('date').inventory_value_PKR.sum().mean()
    annual_issues=(f.issues*f.unit_value_PKR).sum()*365/f.date.nunique()
    turns=ratio(annual_issues,avg_value)
    metrics([('Closing inventory value',money(last.inventory_value_PKR.sum())),('Mean inventory value',money(avg_value)),('Value-based annual turns',num(turns)),('Value-based days inventory',num(ratio(365,turns)))])
    chart(px.line(f.groupby('date',as_index=False).inventory_value_PKR.sum(),x='date',y='inventory_value_PKR',title='Daily inventory value (PKR)'))
    chart(px.bar(last.groupby('location',as_index=False).inventory_value_PKR.sum(),x='location',y='inventory_value_PKR',title='Closing inventory value by site (PKR)'))
    options=st.sidebar.multiselect('Scenarios',s.scenario.tolist(),default=s.scenario.tolist())
    selected=s[s.scenario.isin(options)]
    base=s.set_index('scenario').loc['Baseline']; improved=s.set_index('scenario').loc['Improved']
    st.subheader('Baseline versus improved policy (fixed comparison)')
    metrics([('Baseline cost',money(base.total_cost)),('Improved cost',money(improved.total_cost)),('Simulated cost reduction',pct(1-improved.total_cost/base.total_cost)),('Regional fill rate',pct(improved.regional_fill_rate))])
    metrics([('Additional average inventory value',money(improved.avg_inventory_value-base.avg_inventory_value)),('Avoided shortage cost',money(base.shortage_cost-improved.shortage_cost)),('Baseline regional fill rate',pct(base.regional_fill_rate))])
    if not selected.empty:
        c1,c2=st.columns(2)
        with c1: chart(px.bar(selected,x='scenario',y=['holding_cost','ordering_cost','shortage_cost'],title='Simulated cost breakdown (PKR)'))
        with c2: chart(px.bar(selected,x='scenario',y='regional_fill_rate',title='Regional fill rate by scenario').update_yaxes(tickformat='.0%'))
        chart(px.scatter(selected,x='avg_inventory_value',y='regional_fill_rate',color='scenario',hover_name='scenario',title='Service versus cash trade-off').update_yaxes(tickformat='.0%'))
        table(selected)
        st.subheader('Scenario exceptions: low fill-rate SKU-location pairs'); table(detail[detail.scenario.isin(options)&detail.fill_rate.lt(.95)].sort_values('fill_rate'))
    st.info('Recommendation: pilot the improved policy, subject to cash availability and storage capacity. Reassess if incremental financing or storage costs outweigh simulated savings, or if supplier disruption makes the service target infeasible. Scenario costs are model outputs, not audited company savings.')
st.divider(); st.caption('Source: existing synthetic inventory fact, production, replenishment, ABC–XYZ and policy scenario CSVs. No confidential company data.')

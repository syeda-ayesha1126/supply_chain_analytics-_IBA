from pathlib import Path
import pandas as pd
import numpy as np
R=Path(__file__).resolve().parent
read=lambda n: pd.read_csv(R/(n+'.csv'))
d,i,f,c,o,s,p,e=[read(n) for n in ['demand_daily','inventory_daily','dashboard_fact','costs_and_policy','replenishment_orders','sites_and_locations','production_daily','exceptions']]
k=['date','sku','location']; sk=k[1:]; checks=[]
def check(name,ok,detail=''):
    checks.append((name,'PASS' if bool(ok) else 'FAIL',detail))
def close(a,b): return np.allclose(a,b,atol=1e-6,rtol=0)
for name,t in [('Demand',d),('Inventory',i),('Fact',f)]:
    check(name+' unique daily keys',not t.duplicated(k).any(),len(t))
check('Minimum observations',len(d)>=15000,len(d))
check('Minimum time span',pd.to_datetime(d.date).max()>=pd.to_datetime(d.date).min()+pd.DateOffset(months=24),str(d.date.min())+' to '+str(d.date.max()))
check('Daily key agreement',set(map(tuple,d[k].values))==set(map(tuple,i[k].values))==set(map(tuple,f[k].values)))
check('Policy key uniqueness',not c.duplicated(sk).any())
check('Policy foreign keys',set(map(tuple,d[sk].values))<=set(map(tuple,c[sk].values)))
check('Location foreign keys',set(d.location)<=set(s.location))
check('Demand balance',close(d.gross_demand,d.fulfilled_demand+d.lost_sales))
check('Stock balance',close(i.opening_stock+i.receipts-i.issues+i.adjustments,i.closing_stock))
check('Nonnegative stock',i.closing_stock.min()>=-1e-6)
check('Inventory position',close(i.inventory_position,i.closing_stock+i.on_order-i.backorders))
x=i.sort_values(k).sort_values(sk+['date']); prev=x.groupby(sk).closing_stock.shift(); mask=prev.notna()
check('Day-to-day stock continuity',close(x.loc[mask,'opening_stock'],prev[mask]))
check('Order ID uniqueness',o.order_id.is_unique)
received=o.actual_receipt_date.notna(); actual=(pd.to_datetime(o.loc[received,'actual_receipt_date'])-pd.to_datetime(o.loc[received,'order_date'])).dt.days
check('Completed order lead times',close(actual,o.loc[received,'actual_lead_time_days']) and (actual>=0).all())
check('Open order missingness',o.loc[~received,'actual_lead_time_days'].isna().all(),int((~received).sum()))
check('Inventory valuation (half-paisa tolerance)',np.allclose(f.inventory_value_PKR,f.closing_stock*f.unit_value_PKR,atol=.005,rtol=0),float((f.inventory_value_PKR-f.closing_stock*f.unit_value_PKR).abs().max()))
check('Production plan bounds',((p.completed_packs>=0)&(p.completed_packs<=p.planned_packs)).all())
check('Stockout flag consistency',((d.lost_sales>1e-6)==d.stockout_flag.astype(bool)).all())
pd.DataFrame(checks,columns=['check','status','detail']).to_csv(R/'Inventory_Validation_Extended.csv',index=False)
print(pd.DataFrame(checks).to_string(index=False,header=False))

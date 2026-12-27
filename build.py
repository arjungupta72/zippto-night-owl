"""Run locally with a private dataset directory. Only aggregate outputs leave memory."""
import json, sqlite3, sys
from pathlib import Path
import pandas as pd
import numpy as np

root = Path(__file__).resolve().parent
out = root / 'data'
out.mkdir(exist_ok=True)
src = Path(sys.argv[1])
db = sqlite3.connect(sys.argv[2] if len(sys.argv)>2 else ':memory:')
launch = '2026-09-28'
dates = pd.date_range(launch, periods=56).strftime('%Y-%m-%d')
def read(name):
    return pd.read_csv(src / (name+'.csv'))

x = read('orders')
stores = read('stores').set_index('store_id')
cost = json.loads((src/'cost_sheet.json').read_text())
rider = read('cost_rider_by_hour').set_index('hour').rider_cost_per_order
assert stores.index.is_unique and rider.index.is_unique
utc = x.created_at.str.endswith('Z')
assert utc.equals(x.source_system.eq('legacy_pos'))
# Parse the clock, then shift only UTC rows. India uses a constant offset.
clock = pd.to_datetime(x.created_at.str.rstrip('Z'),format='mixed')
x['ist'] = clock + pd.to_timedelta(utc.astype(int)*330, unit='min')
canonical = x.store_id.map(stores.city)
audit = dict(raw=len(x),utc=int(utc.sum()),city_changes=int((x.city!=canonical).sum()),
             spellings=x.city.nunique(),duplicates=int(x.order_id.duplicated().sum()),
             exact_duplicates=int(x.duplicated().sum()))
assert canonical.notna().all()
x['city'] = canonical
dupes = x[x.order_id.duplicated(False)].drop(columns=['source_system','created_at'])
assert not dupes.drop_duplicates().order_id.duplicated().any()
x = x.drop_duplicates('order_id')
audit.update(unique=len(x), tests=int(x.is_test.sum()))
x = x[~x.is_test]
refunds = x[x.status=='REFUNDED'].copy()
assert refunds.order_id.str.endswith('-R').all() and (refunds.gmv<0).all()
refunds.index = refunds.order_id.str.removesuffix('-R')
o = x[x.status=='DELIVERED'].copy().set_index('order_id')
assert o.index.is_unique and refunds.index.is_unique
o['refund'] = -o.index.to_series().map(refunds.gmv).fillna(0)
audit.update(refunds=len(refunds), cancelled=int((x.status=='CANCELLED').sum()),
             delivered=len(o),unmatched=int((~refunds.index.isin(o.index)).sum()))
print(audit,flush=True)
assert audit['unmatched']==0 and np.isclose(o.refund.sum(),-refunds.gmv.sum())
assert len(o)+len(refunds)+audit['cancelled']==len(x)
o['date'] = o.ist.dt.strftime('%Y-%m-%d')
o['hour'] = o.ist.dt.hour
o['user_id'] = o.customer_id
o['on_time'] = (o.delivered_minutes<=o.promised_minutes).astype(int)
o['margin'] = ((o.gmv-o.discount)*cost['gross_margin_on_goods']+o.delivery_fee
               -o.hour.map(rider)-cost['packaging_cost_per_order'])
assert o.margin.notna().all() and o.date.max()==dates[-1]
a = read('experiment_assignment').merge(read('customers'),on='customer_id',validate='1:1',how='left')
a['arm'] = a.experiment_group.replace({'free_delivery':'treatment'})
a['user_id'] = a.customer_id
assert a.city.notna().all() and o.user_id.isin(a.user_id).all()
assert set(a.arm)=={'control','treatment'} and a.assigned_at.eq(launch).all()
post = o[o.date>=launch].copy()
night = post[post.hour<4]
enabled = stores[stores.night_enabled].index
assert night.store_id.isin(enabled).all()
grid = pd.MultiIndex.from_product([enabled,dates],names=['store_id','date'])
counts = night.groupby(['store_id','date']).size().reindex(grid,fill_value=0)
fixed = counts.rename('n').reset_index()
fixed['city'] = fixed.store_id.map(stores.city)
fixed['cost'] = cost['night_store_cost_per_store_per_night_inr']
audit.update(store_nights=len(fixed), empty=int((counts==0).sum()))
# Allocate by order on active nights and equally across four hours on empty nights.
post['charge'] = 0.
post.loc[night.index,'charge'] = fixed.cost.iloc[0]/night.groupby(['store_id','date']).gmv.transform('size')
from rollup import export
export(post,a,fixed,out)
stats=pd.Series(audit,name='value').rename_axis('metric').reset_index()
stats.to_csv(out/'audit.csv',index=False)
for name,table in [('orders',o[['store_id','user_id','date','hour','gmv','margin','city','on_time','refund']]),
                   ('assignments',a[['user_id','arm','city']]),('fixed',fixed),('audit',stats)]:
    table.to_sql(name,db,index=False,if_exists='replace',chunksize=10000)
db.execute('CREATE INDEX user_time ON orders(user_id,date)')
db.commit()
sql = (root/'economics.sql').read_text()
econ = pd.read_sql_query(sql,db)
dashboard = pd.read_csv(out/'hourly.csv').groupby(['city','hour'])[['orders','gmv','margin','charge']].sum()
reference = econ.set_index(['city','hour'])
for actual,expected in [('orders','orders'),('gmv','gmv'),('margin','contribution'),('charge','fixed_cost')]:
    assert np.allclose(dashboard[actual].reindex(reference.index,fill_value=0),reference[expected],atol=.0001,rtol=0)
assert np.isclose(econ.fixed_cost.sum(),fixed.cost.sum())
econ.to_csv(out/'economics.csv',index=False,float_format='%.4f')
print('Verified all',len(econ),'city-hour cells')
import answers, experiment
answers.run(db,root)
experiment.run(db,root)
db.close()

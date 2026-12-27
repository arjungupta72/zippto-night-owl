"""Dashboard aggregates. Precompute distinct-customer counts at every filter level."""
from itertools import product
import pandas as pd
import numpy as np

def export(post,a,fixed,out):
    p=post.copy()
    p['arm']=p.user_id.map(a.set_index('user_id').arm)
    p['week']=((pd.to_datetime(p.date)-pd.Timestamp('2026-09-28')).dt.days//7)+1
    p['period']=np.where(p.hour<4,'Night','Day')
    keys=['week','city','hour','arm']
    t=p.groupby(keys).agg(orders=('gmv','size'),gmv=('gmv','sum'),variable=('margin','sum'),
        charge=('charge','sum'),on_time=('on_time','sum'),store_count=('store_id','nunique'))
    for row in fixed[fixed.n==0].itertuples():
        week=(pd.Timestamp(row.date)-pd.Timestamp('2026-09-28')).days//7+1
        for hour,arm in product(range(4),['control','treatment']):
            key=(week,row.city,hour,arm)
            if key not in t.index:
                t.loc[key,:]=0
            t.loc[key,'charge']+=row.cost/8
    t['margin']=t.variable-t.charge
    t['eligible']=t.orders
    assert np.isclose(t.charge.sum(),fixed.cost.sum()) and t.orders.sum()==len(p)
    t.reset_index().to_csv(out/'hourly.csv',index=False,float_format='%.6f')
    frames=[]
    dims=['city','period','week','arm']
    for mask in product([False,True],repeat=4):
        selected=[k for k,include in zip(dims,mask) if include]
        counts=p.groupby(selected+['user_id']).size().rename('n').reset_index()
        counts['repeat_buyers']=(counts.n>=2).astype(int)
        counts['buyers']=1
        for k in set(dims)-set(selected):
            counts[k]='All'
        frames.append(counts.groupby(dims)[['buyers','repeat_buyers']].sum())
    pd.concat(frames).reset_index().to_csv(out/'repeat.csv',index=False)

"""Compare dashboard data with SQL summaries of individual deliveries. Local use only."""
import csv
import sqlite3
import sys
from itertools import product
from pathlib import Path
from math import isclose

root = Path(__file__).resolve().parent
db = sqlite3.connect(Path(sys.argv[1]).resolve().as_uri()+'?mode=ro', uri=True)
def read(name):
    with (root/'data'/name).open() as f:
        return list(csv.DictReader(f))
hours = read('hourly.csv')
repeat = {(r['city'],r['period'],r['week'],r['arm']):r for r in read('repeat.csv')}
db.executescript("""
CREATE TEMP TABLE base AS
SELECT o.city, CASE WHEN hour<4 THEN 'Night' ELSE 'Day' END AS period,
 CAST(1+CAST((julianday(o.date)-julianday('2026-09-28'))/7 AS INTEGER) AS TEXT) AS week,
 a.arm,o.user_id,gmv,on_time,margin,
 CASE WHEN hour<4 THEN f.cost/f.n ELSE 0 END AS allocated
FROM orders o JOIN assignments a USING(user_id)
LEFT JOIN fixed f ON f.store_id=o.store_id AND f.date=o.date
WHERE o.date>='2026-09-28';
""")
assert db.execute("select count(*) from fixed where n=0").fetchone()[0]==0, 'v1.1 validation expects no idle stores'
dims=['city','period','week','arm']
for row in hours:
    row['period']='Night' if int(row['hour'])<4 else 'Day'
checked=0
for mask in product([False,True],repeat=4):
    # Each grouping level counts customers afresh, including the combined city total.
    cols=','.join(name if keep else "'All'" for keep,name in zip(mask,dims))
    query=f"""
    WITH users(k0,k1,k2,k3,user_id,n,g,t,m) AS (
      SELECT {cols},user_id,count(*) n,sum(gmv) g,sum(on_time) t,sum(margin-allocated) m
      FROM base GROUP BY 1,2,3,4,5
    )
    SELECT k0,k1,k2,k3,
       SUM(n),SUM(g),SUM(t),SUM(m),COUNT(*),SUM(n>=2)
       FROM users GROUP BY 1,2,3,4
    """
    for *keys,n,g,t,m,b,r in db.execute(query):
        subset=[row for row in hours if all(v=='All' or row[d]==v for d,v in zip(dims,keys))]
        expected=repeat[tuple(keys)]
        assert (b,r)==(int(expected['buyers']),int(expected['repeat_buyers'])), keys
        for k,v in [('orders',n),('gmv',g),('on_time',t),('eligible',n),('margin',m)]:
            assert isclose(sum(float(row[k]) for row in subset),v,abs_tol=.001,rel_tol=0),(keys,k)
        checked+=1
assert checked==len(repeat)==405
print('All 405 selections matched SQL, including distinct buyers and allocated store charges.')

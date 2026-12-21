"""Independent pandas re-computation of headline answers (no SQL, no shared code)."""
import pandas as pd, numpy as np
o=pd.read_csv('data/orders.csv')
t=pd.to_datetime(o.created_at.str.rstrip('Z').str.replace('T',' '))
o['t']=t+pd.to_timedelta(np.where(o.created_at.str.endswith('Z'),330,0),unit='m')
o=o.drop_duplicates(['order_id','customer_id','t','gmv','status']); o=o[~o.customer_id.str.contains('TEST')]
d=o[o.status=='DELIVERED']; p=d[d.t>='2026-09-28']; night=p.t.dt.hour<4; n=p[night]
rider=n.t.map(lambda x:58)
cm=(0.22*(n.gmv-n.discount)+n.delivery_fee-rider-7).sum()-16*56*2300
a=pd.read_csv('data/experiment_assignment.csv'); per=n.groupby('customer_id').size().reindex(a.customer_id,fill_value=0).groupby(a.experiment_group.values).mean()
got=dict(q1=len(d),q3=round(100*night.mean(),2),q6_night=round(cm/len(n),2),q8=round(100*(n.customer_id.value_counts()>=2).mean(),2),q12_lift=round(100*(per.free_delivery/per.control-1),2))
want=dict(q1=316981,q3=16.89,q6_night=-21.52,q8=85.72,q12_lift=14.85)
print(got); assert got==want,'mismatch'; print('all match')

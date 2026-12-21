import duckdb, json, re, numpy as np, pandas as pd
from scipy import stats
con=duckdb.connect()
con.execute(open('sql/01_clean.sql').read())
q=lambda s:con.execute(s).df()
answers=[]
for block in re.split(r'(?m)^-- (?=Q\d)',open('sql/02_questions.sql').read())[1:]:
    title,sql=block.split('\n',1); r=q(sql); answers.append((title,sql.strip(),r)); print(title,'\n',r.to_string(index=False))
open('outputs/answers.md','w').write('# Answer table\n\n'+'\n'.join(f"## {t}\n```\n{r.to_string(index=False)}\n```\n```sql\n{s}\n```\n" for t,s,r in answers))
o=q('select * from orders'); o.to_parquet('data/clean_orders.parquet')
def show(n,d): d.to_csv(f'outputs/{n}.csv'); print(f'\n== {n}\n{d.round(4).to_string()}')
show('cleaning_counts',q("""select 'raw' step,count(*) n from raw union all select 'after dedup',count(*) from dedup union all
 select 'after test removal',count(*) from no_test union all select 'delivered orders',count(*) from orders union all
 select 'duplicate test rows (within dups)',count(*)-count(distinct order_id||status) from typed where is_test union all
 select 'test rows after dedup',count(*) from dedup where is_test union all
 select 'non-canonical city rows',count(*) from raw where city not in ('Bengaluru','Mumbai','Gurugram','Hyderabad') union all
 select 'refund rows (clean)',count(*) from no_test where status='REFUNDED' union all
 select 'cancelled rows (clean)',count(*) from no_test where status='CANCELLED'"""))
p=o[o.since_launch]
def econ(keys,d=p):
    g=d.groupby(keys)
    t=g[['gmv','discount','net_revenue','delivery_fee','rider_cost','packaging','store_cost','cm']].mean()
    t.insert(0,'orders',g.size()); t['cm_after_refunds']=t.cm-g.refund_gmv.mean(); return t
show('econ_night_day',econ('is_night')); show('econ_band',econ('hour_band')); show('econ_city',econ(['city','is_night'])); show('econ_week',econ(['week','is_night']))
st=econ('store_id',p[p.is_night]); st['orders_per_night']=st.orders/56; st['total_cm']=st.cm*st.orders; show('store_night',st.sort_values('cm'))
# ---- experiment
ex=q('select e.*,c.city,c.signup_date from experiment e join customers c using(customer_id)').set_index('customer_id')
def agg(d,**k): return d.groupby('customer_id').agg(**k)
n=p[p.is_night].assign(var_cm=lambda d:d.cm+d.store_cost)
ex=ex.join(agg(n,night_orders=('cm','size'),night_gmv=('gmv','sum'),night_var_cm=('var_cm','sum'),night_cm=('cm','sum')))
ex=ex.join(agg(p[~p.is_night],day_orders=('cm','size'),day_cm=('cm','sum')))
ex=ex.join(agg(o[~o.since_launch],pre_orders=('cm','size'),pre_gmv=('gmv','sum'))).fillna({c:0 for c in ['night_orders','night_gmv','night_var_cm','night_cm','day_orders','day_cm','pre_orders','pre_gmv']})
ex['converted']=(ex.night_orders>0).astype(float); ex['total_orders']=ex.night_orders+ex.day_orders; ex['total_var_cm']=ex.night_var_cm+ex.day_cm
F,C=ex[ex.experiment_group=='free_delivery'],ex[ex.experiment_group=='control']
def diff(metric,a,b):
    d=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b))
    return dict(metric=metric,free=a.mean(),control=b.mean(),diff=d,lo=d-1.96*se,hi=d+1.96*se,lift_pct=100*d/abs(b.mean()) if b.mean() else np.nan,p=2*stats.norm.sf(abs(d/se)))
def ratio(metric,num,den):  # per-order metric, clustered by user (delta method)
    r=[]
    for g in (F,C):
        x,y=g[num],g[den]; R=x.sum()/y.sum(); r.append((R,(x-R*y).var()/len(g)/y.mean()**2))
    d=r[0][0]-r[1][0]; se=np.sqrt(r[0][1]+r[1][1])
    return dict(metric=metric,free=r[0][0],control=r[1][0],diff=d,lo=d-1.96*se,hi=d+1.96*se,lift_pct=100*d/abs(r[1][0]),p=2*stats.norm.sf(abs(d/se)))
E_=[diff(m,F[c],C[c]) for m,c in [('night conversion','converted'),('night orders / user','night_orders'),('day orders / user','day_orders'),('all orders / user','total_orders'),('night variable CM / user (Rs)','night_var_cm'),('total variable CM / user (Rs)','total_var_cm')]]
E_.append(diff('night orders per converter',F[F.converted>0].night_orders,C[C.converted>0].night_orders))
E_+= [ratio('night AOV (Rs)','night_gmv','night_orders'),ratio('night variable CM / order','night_var_cm','night_orders'),ratio('night loaded CM / order','night_cm','night_orders')]
show('experiment',pd.DataFrame(E_).set_index('metric'))
bal=[diff(c,F[c],C[c]) for c in ['pre_orders','pre_gmv']]
sd=lambda d:(pd.to_datetime(d.signup_date)-pd.Timestamp('2026-01-01')).dt.days
bal.append(diff('signup day',sd(F),sd(C)))
show('balance',pd.DataFrame(bal).set_index('metric'))
chk={'srm_p':stats.chisquare([len(F),len(C)]).pvalue,'city_p':stats.chi2_contingency(pd.crosstab(ex.city,ex.experiment_group)).pvalue,'n_free':len(F),'n_control':len(C)}
# CUPED with pre-period orders
th=np.cov(ex.pre_orders,ex.night_orders)[0,1]/ex.pre_orders.var(); adj=ex.night_orders-th*(ex.pre_orders-ex.pre_orders.mean())
show('cuped',pd.DataFrame([diff('night orders/user CUPED',adj[F.index],adj[C.index])]).set_index('metric'))
w=n.groupby(['customer_id','week']).size().unstack(fill_value=0).reindex(ex.index,fill_value=0)
show('novelty',pd.DataFrame([diff(f'week {k}',w.loc[F.index,k],w.loc[C.index,k]) for k in w.columns]).set_index('metric'))
x=w.columns.values-w.columns.values.mean(); slope=pd.Series(w.values@x/(x@x),index=w.index)
show('novelty_slope',pd.DataFrame([diff('per-user weekly slope',slope[F.index],slope[C.index])]).set_index('metric'))
# ---- bonus: do night users order more by day? difference-in-differences (observational)
ex['post_day']=ex.day_orders/8; ex['pre_day']=ex.pre_orders/8; ex['chg']=ex.post_day-ex.pre_day
a,b=ex[ex.converted==1],ex[ex.converted==0]
show('did',pd.DataFrame([diff(m,a[c],b[c]) for m,c in [('pre day orders/wk','pre_day'),('post day orders/wk','post_day'),('change (DiD)','chg')]]).rename(columns={'free':'night_users','control':'non_night'}).set_index('metric'))
# ---- bonus: 4-week night demand forecast by city
s=p[p.is_night].groupby([p.ts_ist.dt.normalize(),'city']).size().unstack(fill_value=0)
def design(i,kind):
    t=i/7; dow=np.eye(7)[i%7]
    tr={'linear':[t],'log':[np.log1p(t)],'flat':[]}[kind]
    return np.column_stack([dow]+tr)
def fc(y,h,kind):
    m=len(y); idx=np.arange(m+h)
    if kind=='flat': return np.array([y[m-28:][(np.arange(m-28,m)%7)==d%7].mean() for d in idx[m:]])
    b=np.linalg.lstsq(design(idx[:m],kind),np.log(y),rcond=None)[0]; return np.exp(design(idx[m:],kind)@b)
bt=[]
for kind in ['flat','log','linear']:
    for h in [14,28]:
        e=[np.abs(fc(s[c].values[:-h],h,kind)-s[c].values[-h:]).sum() for c in s]
        bt.append((kind,h,100*sum(e)/s.values[-h:].sum()))
bt=pd.DataFrame(bt,columns=['model','holdout_days','wape_pct']); show('backtest',bt)
best=bt.groupby('model').wape_pct.mean().idxmin()
f=pd.DataFrame({c:fc(s[c].values,28,best) for c in s},index=pd.date_range(s.index[-1]+pd.Timedelta('1D'),periods=28))
f.to_csv('outputs/forecast_daily.csv'); weekly=f.groupby(np.arange(28)//7+1).sum(); show('forecast_weekly',weekly)
s.to_csv('outputs/night_daily.csv'); chk['forecast_model']=best
# ---- bonus: break-even
pn=p[p.is_night]; unit=(pn.cm+pn.store_cost).mean()
chk.update(unit_before_store=unit, breakeven_orders_per_store_night=2300/unit if unit>0 else None,
  orders_per_store_night=len(pn)/896, night_loss_8wk=pn.cm.sum(), day_cm_8wk=p[~p.is_night].cm.sum(), refunds_night=pn.refund_gmv.sum())
show('store_night_dist',pn.groupby(['store_id',pn.ts_ist.dt.date]).size().describe().to_frame())
# M2: hour band x city
show('econ_band_city',econ(['hour_band','city']))
# covariate-adjusted effect (signup date is imbalanced)
X=np.column_stack([np.ones(len(ex)),(ex.experiment_group=='free_delivery').astype(float),sd(ex),ex.pre_orders,pd.get_dummies(ex.city,drop_first=True).astype(float)])
adj_tbl=[]
for m in ['night_orders','total_var_cm']:
    y=ex[m].values; bi=np.linalg.inv(X.T@X); beta=bi@X.T@y; r=y-X@beta; V=bi@((X*(r**2)[:,None]).T@X)@bi
    se=np.sqrt(V[1,1]); adj_tbl.append((m,beta[1],beta[1]-1.96*se,beta[1]+1.96*se))
show('adjusted',pd.DataFrame(adj_tbl,columns=['metric','effect','lo','hi']).set_index('metric'))
# scenarios, 8 weeks: fee charged to all = control-group behaviour scaled to all users
cn=n[n.customer_id.isin(C.index)]; k=len(ex)/len(C); sc=[]
for name,cities,d,mult in [('As is (half free)',None,n,1),('Free delivery for all',None,n[n.customer_id.isin(F.index)],len(ex)/len(F)),
  ('Rs 25 fee for all, 4 cities',None,cn,k),('Rs 25 fee, Bengaluru + Mumbai only',['Bengaluru','Mumbai'],cn,k),('Stop nights',[],cn,k)]:
    cs=cities if cities is not None else ['Bengaluru','Mumbai','Gurugram','Hyderabad']
    d2=d[d.city.isin(cs)]; orders=len(d2)*mult; store=len(cs)*4*56*2300; var=d2.var_cm.sum()*mult
    sc.append((name,round(orders),round(var),store,round(var-store)))
show('scenarios',pd.DataFrame(sc,columns=['scenario','night_orders','variable_cm','store_cost','night_cm']).set_index('scenario'))
# 3 night stores per city (Bengaluru + Mumbai, fee for all), after refunds, by share of demand retained
bm=cn[cn.city.isin(['Bengaluru','Mumbai'])]; per_order=(bm.var_cm-bm.refund_gmv).mean()
show('three_stores',pd.DataFrame([(r,round(len(bm)*k*r*per_order-6*56*2300)) for r in [1.0,0.95,0.9,0.85]],columns=['demand_retained','night_cm_after_refunds']).set_index('demand_retained'))
json.dump(chk,open('outputs/checks.json','w'),indent=1,default=float); print(chk)

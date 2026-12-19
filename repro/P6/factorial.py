from run import *
from linear import rho
test=cases(598060,200)
models={'base':(.01,.025,0,0),'remote':(.01,.025,.15,0),'local':(.01,.025,0,.125),'both':(.01,.025,.15,.125)}
d=run(models,test,.005)
v=run(models,test,.01)
d['diff']=abs(d.peak-v.peak)
d['rho']=[rho(z,float(z.db==0)) for z in d.rename(columns={'T':'Tsec'}).itertuples()]
d.to_csv('trials.csv',index=False)
s=d.groupby('model').agg(peak=('peak','mean'),above=('peak',lambda x:sum(x>50)),iae=('iae','mean'),effort=('effort','mean'),soc=('at_limit_s',lambda x:sum(x>0)),passed=('rho',lambda x:sum(x<1)),worst=('rho','max'),diff=('diff','max'));s.to_csv('summary.csv');print(s)
rng=np.random.default_rng(598061);ix=rng.integers(0,200,(10000,200));rows=[]
for metric in ['peak','iae','effort']:
 a=d.pivot(index='case',columns='model',values=metric)
 for label,x in [('remote_only',a.remote-a.base),('local_only',a.local-a.base),('remote_given_local',a.both-a.local),('interaction',a.both-a.local-a.remote+a.base)]:
  rows.append([metric,label,x.mean(),*np.quantile(x.values[ix].mean(1),[.025,.975])])
pd.DataFrame(rows,columns='metric contrast mean low high'.split()).to_csv('contrasts.csv',index=False)

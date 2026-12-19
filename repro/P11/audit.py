import pandas as pd,numpy as np,sys
sys.path.insert(0,'../P7')
from linear import rho
a=pd.read_csv('trial.csv')
d=a[a.model=='exact'].copy().rename(columns={'T':'Tsec'})
d['rho']=[rho(r,float(r.db==0)) for r in d.itertuples()]
d['headroom']=np.minimum((d.soc-.2)*d.capacity*d.eta,(.8-d.soc)*d.capacity/d.eta)
d[['case','rho','headroom']].to_csv('audit.csv',index=False)
print((d.rho<1).sum(),d.rho.max(),(d.headroom>.15).sum(),sum((d.rho<1)&(d.headroom>.15)))
b=pd.read_csv('comparators.csv')
r=np.random.default_rng(598081);ix=r.integers(0,200,(10000,200));rows=[]
for k in ['peak','iae','effort','at_limit_s']:
 x=pd.concat([a,b]).pivot(index='case',columns='model',values=k)
 if k=='at_limit_s':x=(x>0).astype(float)
 for m,n in [('exact','sigmoid'),('exact','fixed'),('a2b0.005g1','a2b0.005g0'),('a2b-0.005g1','a2b-0.005g0'),('a2b0.005g1','sigmoid_plus'),('a2b-0.005g1','sigmoid_minus')]:
  z=(x[m]-x[n]).values;rows.append([m,n,k,z.mean(),*np.quantile(z[ix].mean(axis=1),[.025,.975])])
pd.DataFrame(rows,columns='model ref metric delta low high'.split()).to_csv('paired.csv',index=False)

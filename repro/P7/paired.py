import pandas as pd,numpy as np
d=pd.read_csv('all.csv').query('dt==0.005')
ix=np.random.default_rng(598063).integers(0,200,(10000,200))
rows=[]
for eta,g in d.groupby('eta'):
 for m in ['peak','iae','effort']:
  a=g.pivot(index='case',columns='share',values=m)
  for s in a.columns[1:]:
   v=(a[s]-a[0]).values
   rows.append([eta,m,s,v.mean(),*np.quantile(v[ix].mean(1),[.025,.975]),sum(v<0)])
pd.DataFrame(rows,columns='eta metric share diff low high lower'.split()).to_csv('paired.csv',index=False)

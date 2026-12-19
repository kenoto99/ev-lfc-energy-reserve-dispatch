import pandas as pd,numpy as np,matplotlib.pyplot as plt
rng=np.random.default_rng(598071)
rows=[]
for file in ['out','stress']:
 d=pd.read_csv(file+'.csv')
 ix=rng.integers(0,d['case'].nunique(),(10000,d['case'].nunique()))
 for field in ['peak','iae','effort','at_limit_s']:
  a=d.pivot(index='case',columns='model',values=field)
  if field=='at_limit_s':a=(a>0).astype(int)
  for ref in a.columns.drop('reserve'):
   v=(a.reserve-a[ref]).values
   rows.append([file,field,ref,v.mean(),*np.quantile(v[ix].mean(1),[.025,.975]),sum(v<0),sum(v>0)])
pd.DataFrame(rows,columns='sample field reference mean low high lower higher'.split()).to_csv('contrasts.csv',index=False)
f,ax=plt.subplots(1,3,figsize=(7,2.55),layout='constrained')
plt.rcParams['pdf.fonttype']=42
for a,(field,label) in zip(ax,[('peak','Peak change (mHz)'),('iae','Integrated error (pu s)'),('effort','Throughput (pu s)')]):
 q=pd.read_csv('contrasts.csv').query('field==@field and reference in ["local","fixed50"]')
 for j,(m,r) in enumerate([('out','fixed50'),('out','local'),('stress','fixed50'),('stress','local')]):
  p=q[(q['sample']==m)&(q.reference==r)].iloc[0]
  a.plot([p.low,p.high],[-j,-j],color='#195378',lw=1.6)
  a.scatter(p['mean'],-j,color=['#007972','#b54919'][j%2],s=20,zorder=4)
 a.axvline(0,ls=':',color='gray');a.axhline(-1.5,lw=.6,color='#ccc')
 a.set_yticks([0,-1,-2,-3],['Main vs fixed','Main vs local','Stress vs fixed','Stress vs local'] if field=='peak' else ['']*4)
 a.tick_params(labelsize=7);a.set_title(label,size=8);a.set_ylim(-3.6,.6);a.spines[['top','right','left']].set_visible(False)
plt.savefig('../../adaptive.pdf')

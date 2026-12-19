import numpy as np,pandas as pd
a,b=[pd.read_csv(x+'.csv') for x in ['fine','coarse']]
keys=['design','model','case','seed']
assert a[keys].equals(b[keys]) and len(a)==7200 and a.groupby('case').seed.nunique().max()==1
for d in [a,b]:
 d['hit']=(d.at_limit_s>0).astype(int);d['floor']=(d.low>0).astype(int)
 assert (d.hit<=d.floor).all() and d.mismatch.max()<1e-12 and d.excess.max()<1e-12
 assert np.allclose((d.soc-d.endSOC)*d.capacity,((d.effort+d.actualE)/d.eta-(d.effort-d.actualE)*d.eta)/2,atol=1e-9,rtol=0)
a['flip']=a.hit!=b.hit;a['flipL']=a.floor!=b.floor;a['err']=abs(a.peak-b.peak)
g=a.groupby(['design','model'],sort=False)
s=g[['peak','iae','effort','low']].mean()
s['ret']=100*g.scheduled.sum()/g.requested.sum()
for k in ['hit','floor','flip','flipL']:s[k]=g[k].sum()
s['err']=g.err.max();s.to_csv('summary.csv')
print(s.round(4).to_string())
print('diff',a.flip.sum(),a.flipL.sum(),a.err.max())
ix=np.random.default_rng(598121).integers(0,240,(10000,240))
rows=[]
def compare(des,m,other,n,field):
 z=(p[des,m]-p[other,n]).values
 q=np.quantile(z[ix].mean(1),[.025,.975])
 rows.append([des,m,other,n,field,z.mean(),*q,sum(z<0),sum(z>0)])
for k in ['peak','iae','effort','hit','floor','low']:
 p=a.pivot(index='case',columns=['design','model'],values=k)
 for des in a.design.unique():
  for m in ['R13','R75','R88','R150']:
   for n in ['fixed','sigmoid','R75','R88']:
    if m!=n:compare(des,m,des,n,k)
   if des!='exact':compare(des,m,'exact',m,k)
t=pd.DataFrame(rows,columns='design policy other ref metric delta lo hi lower higher'.split())
t.to_csv('paired.csv',index=False)
print(t.query("design=='exact' and policy=='R88' and metric in ['peak','low','iae']").round(5).to_string(index=False))
a.groupby(['design','model','delay','avail']).agg(n=('case','size'),hits=('hit','sum'),floor=('floor','sum'),meanpeak=('peak','mean')).to_csv('strata.csv')
with open('../../tabI.tex','w') as out:
 for m in a.model.unique():
  r=s.loc['exact',m]
  lab={'fixed':'Fixed','sigmoid':'Sigmoid'}.get(m,'0.'+m[1:].zfill(3))
  out.write(f'{lab} & {r.peak:.3f} & {r.iae:.4f} & {r.effort:.4f} & {r.ret:.1f} & '+ ' & '.join(f"{s.loc[(des,m),'hit']}/{s.loc[(des,m),'floor']}" for des in a.design.unique())+r'\\'+'\n')
 out.write(r'\bottomrule'+'\n')

import numpy as np,pandas as pd
q=pd.read_csv('ablation.csv')
d=q[q.dt==.005].reset_index(drop=True);e=q[q.dt==.01].reset_index(drop=True)
assert d[['case','seed','model','design']].equals(e[['case','seed','model','design']])
print((abs(d.peak-e.peak)).max(),((d.at_limit_s>0)!=(e.at_limit_s>0)).sum(),((d.low>0)!=(e.low>0)).sum())
a=pd.read_csv('fine.csv').query("design=='exact' and reserve>0")
x=pd.concat([a,d]);assert x.groupby('case').seed.nunique().max()==1 and x.excess.max()<1e-12
s=x.groupby(['design','model']).agg(peak=('peak','mean'),hits=('at_limit_s',lambda r:sum(r>0)),floor=('low',lambda r:sum(r>0)),low=('low','mean'),iae=('iae','mean'))
print(s.round(4));s.to_csv('ablation_summary.csv')
rows=[]; ix=np.random.default_rng(598122).integers(0,240,(10000,240))
for m,g in x.groupby('model'):
 for k in ['peak','low','at_limit_s']:
  p=g.pivot(index='case',columns='design',values=k)
  for n,t in [('off','exact'),('long','short')]:
   z=(p[n]-p[t]).values
   rows.append([m,k,n,t,z.mean(),*np.quantile(z[ix].mean(1),[.025,.975])])
pd.DataFrame(rows,columns='model metric treatment baseline mean lo hi'.split()).to_csv('ablation_pairs.csv',index=False)
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,3,figsize=(7.05,2.5),layout='constrained')
for ax,k,title in zip(axes,['peak','hits','floor'],['Mean peak (mHz)','SOC limit encounters','Below-floor cases']):
 for name,clr,dy,lab in [('off','#be4b09',.14,'Droop off'),('exact','#00746e',-.14,'Droop on')]:
  vals=s.loc[name].loc[['R13','R75','R88','R150'],k].values
  yy=np.arange(4)+dy
  ax.scatter(vals,yy,c=clr,s=16,label=lab)
  for v,y in zip(vals,yy):ax.annotate(format(v,'.2f' if k=='peak' else '.0f'),(v,y),xytext=(5,0),textcoords='offset points',fontsize=6.5,va='center')
 ax.set_yticks(range(4),['0.013','0.075','0.088','0.150'] if ax==axes[0] else [])
 ax.set_ylim(3.5,-.5);ax.set_xlim(*{'peak':(27,49),'hits':(-1,16),'floor':(-3,50)}[k]);ax.spines[['right','top']].set_visible(False);ax.tick_params(labelsize=7);ax.set_title(title,fontsize=8);ax.grid(axis='x',alpha=.2)
axes[0].set_ylabel('Reserve (pu s)',fontsize=8);axes[1].legend(ncol=2,fontsize=7,loc='upper center',bbox_to_anchor=(.5,-.13),frameon=False)
fig.savefig('../../loop.pdf')

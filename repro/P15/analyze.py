import numpy as np,pandas as pd
metrics=['effort','service','use','peak','iae','tracking','hits']
for a,b in [('test','coarse'),('holdout','repeat')]:
 d=pd.read_csv(a+'.csv');e=pd.read_csv(b+'.csv')
 assert (d[['model','case','seed']]==e[['model','case','seed']]).all().all()
 assert abs(d.use-((d.effort+d.actualE)/d.eta+(d.effort-d.actualE)*d.eta)/2/d.capacity).max()<1e-10
 assert d[d.model=='local'].service.max()==0 and (d.tracking+d.service>=d.target-1e-10).all()
 assert not set(d.seed)&set(pd.read_csv('cal.csv').seed)
 d['diff']=abs(d.peak-e.peak);d['flip']=d.hits!=e.hits
 s=d.groupby('model')[['share','target',*metrics]].mean()
 s.hits=d.groupby('model').hits.sum()
 s.to_csv(a+'_means.csv')
 ix=np.random.default_rng(598104).integers(0,d['case'].nunique(),(10000,d['case'].nunique()))
 rows=[]
 for k in metrics:
  p=d.pivot(index='case',columns='model',values=k)
  ref=p.sigmoid.to_numpy()
  for m in p.columns.drop('sigmoid'):
   z=p[m].to_numpy()-ref
   boot=z[ix].mean(1)
   scale=100/ref.mean() if k in metrics[:3] else 1
   if k in metrics[:3]:boot=100*boot/ref[ix].mean(1)
   rows.append([m,k,z.mean()*scale,*np.quantile(boot,[.025,.975]),np.mean(abs(z))*scale])
 t=pd.DataFrame(rows,columns='model metric delta lo hi absmean'.split())
 t.to_csv(a+'_paired.csv',index=False)
 print(a,d['diff'].max(),d.flip.sum(),d.groupby('case').seed.first().nunique())
 print(t[t.model==t.metric].round(3).to_string(index=False))
 if a=='holdout':
  print(s.round(6).to_string());print(t[(t.model.isin(metrics[:3]))&(t.metric.isin(['peak','iae','tracking']))].round(6).to_string(index=False))
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,3,figsize=(7,2.65),layout='constrained')
rows=[]
for ax,k,name,z in zip(axes,metrics[:3],['Grid throughput (pu s)','Credited service (pu s)','SOC variation (pp)'],[1,1,100]):
 p=d.pivot(index='case',columns='model',values=k)*z
 M=max(p.sigmoid.max(),p[k].max())*1.05
 ax.plot([0,M],[0,M],color='#575757',lw=.7,ls='--')
 ax.scatter(p.sigmoid,p[k],s=9,alpha=.45,c='#007775',edgecolors='none')
 ax.scatter(p.sigmoid.mean(),p[k].mean(),s=35,c='#be4400',marker='D',edgecolors='white',linewidths=.6)
 ax.set(xlim=(0,M),ylim=(0,M));ax.set_aspect('equal');ax.set_title(name,fontsize=8);ax.tick_params(labelsize=7)
 ax.set_xlabel('Adapted sigmoid',fontsize=8)
 if k=='effort':ax.set_ylabel('Calibrated reserve',fontsize=8)
 w=t[t.model==k].set_index('metric')
 fmt=lambda r:f"{r.delta:.2f} [{r.lo:.2f}, {r.hi:.2f}]"
 rows.append(f"{dict(effort='Throughput',service='Service',use='SOC variation')[k]} & {s.loc[k,'share']:.5f} & {fmt(w.loc[k])} & {w.loc[k,'absmean']:.1f} & "+' & '.join(f"{v:.5f}" for v in w.loc['peak',['delta','lo','hi']])+r'\\')
fig.savefig('../../matching.pdf')
open('../../tabG.tex','w').write('\n'.join(rows)+'\n')
with open('../../tabG.tex','a') as f:f.write(r'\bottomrule'+'\n')

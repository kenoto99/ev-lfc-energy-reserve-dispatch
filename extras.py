import numpy as np,pandas as pd,matplotlib.pyplot as p
from matplotlib.patches import FancyBboxPatch
p.rcParams.update({'font.size':8,'pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
navy,teal,orange='#15364e','#007b7c','#b64319'
f,a=p.subplots(figsize=(7.05,2.52));a.set(xlim=(0,100),ylim=(0,36));a.axis('off')
def box(x,y,w,s,col=navy):
 a.add_patch(FancyBboxPatch((x,y),w,6,boxstyle='round,pad=.1,rounding_size=.65',lw=.9,ec=col,fc=col+'0b'))
 a.text(x+w/2,y+3,s,ha='center',va='center',color=col,fontsize=7.6)
def path(points,col=navy):
 x,y=zip(*points[:-1]);a.plot(x,y,color=col,lw=1)
 a.annotate('',points[-1],points[-2],arrowprops=dict(arrowstyle='-|>',color=col,shrinkA=0,shrinkB=0,lw=1))
box(1,17,14,'Area 1 PI\n2–4 s');box(23,27,22,'Generation share\n1 − α');box(23,17,22,'Remote share α\ndelay + hold',orange);box(23,6,22,'Local droop\n100 ms',teal);box(52,12,19,'EV lag, power\nand SOC limits',teal);box(80,17,19,'Two areas\nand tie line')
path([(15,20),(19,20),(19,30),(23,30)]);path([(19,20),(23,20)],orange);path([(45,30),(89,30),(89,23)])
path([(45,20),(48,20),(48,16.5),(52,16.5)],orange);path([(45,9),(48,9),(48,13.5),(52,13.5)],teal)
path([(71,15),(75,15),(75,19),(80,19)],teal);path([(89,17),(89,2),(8,2),(8,17)]);path([(18,2),(18,9),(23,9)],teal)
a.text(51,2.8,'Area 1 frequency and tie flow for ACE',ha='center',color=navy);a.text(19,10,'$f_1$',color=teal)
f.subplots_adjust(0,0,1,1);f.savefig('system.pdf');p.close(f)
t=pd.read_csv('repro/P7/trace.csv')
f,ax=p.subplots(3,2,figsize=(7.08,4.3),sharex=True,sharey=False,layout='constrained')
for j,start in enumerate([.205,.5]):
 for s,c,l in [(0,navy,'-'),(.15,teal,'--'),(.5,orange,'-.')]:
  u=t[(t['case']==58)&(t.start==start)&(t.share==s)]
  for i,(key,scale,label) in enumerate([('f1',1000,'Area 1 (mHz)'),('f2',1000,'Area 2 (mHz)'),('soc',100,'SOC (%)')]):
   a=ax[i,j];a.plot(u.time,u[key]*scale,c=c,ls=l,lw=1,label=f'{s:.0%}')
   if not j:a.set_ylabel(label)
   a.grid(axis='y',alpha=.16)
 ax[0,j].set_title(f'Initial SOC {start:.1%}',color=navy,fontsize=9)
 ax[2,j].set_xlabel('Time (s)');ax[2,j].set_xticks(range(0,181,30))
ax[2,0].legend(frameon=False,ncol=3,fontsize=7,loc='lower center',bbox_to_anchor=(.5,1))
for i in [0,1]:
 lo=min(a.get_ylim()[0] for a in ax[i]);hi=max(a.get_ylim()[1] for a in ax[i]);[a.set_ylim(lo,hi) for a in ax[i]]
f.savefig('response.pdf');p.close(f)
d=pd.read_csv('repro/P7/extra.csv')
rng=np.random.default_rng(598065);ix=rng.integers(0,200,(10000,200));rows=[]
for metric in ['peak','effort','iae']:
 a=d.pivot(index='case',columns=['group','share'],values=metric)
 for s in [.15,.5]:
  g=a['fresh'][s]-a['fresh'][0];m=a['middle'][s]-a['middle'][0]
  for name,x in [('fresh',g),('middle',m),('difference',g-m)]:
   rows.append([metric,s,name,x.mean(),*np.quantile(x.values[ix].mean(axis=1),[.025,.975])])
pd.DataFrame(rows,columns='metric share design mean lower upper'.split()).to_csv('replication.csv',index=False)
d=pd.read_csv('repro/P7/extra.csv').query('group=="fresh"')
x=d.pivot(index='case',columns='share',values='peak')
b=d[d.share==.5].set_index('case').copy()
b['delta']=x[.5]-x[0];b['hits']=b.at_limit_s>0
b.groupby(['soc','capacity']).agg(n=('delta','size'),mean=('delta','mean'),median=('delta','median'),hits=('hits','sum'),largest=('delta','max')).to_csv('reserve.csv')

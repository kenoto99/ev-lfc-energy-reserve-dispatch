import matplotlib.pyplot as p,numpy as np,pandas as pd
p.rcParams.update({'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'axes.labelcolor':'#1b3046','axes.titlelocation':'left'})
blue='#006594';red='#bc4a2b';green='#00866d'
def save(f,n):
 f.savefig(n+'.pdf',bbox_inches='tight',pad_inches=.04);p.close(f)
d=pd.read_csv('repro/P6/trials.csv')
f,a=p.subplots(figsize=(3.35,2.35),layout='constrained')
for name,c,ls in zip(['base','remote','local','both'],['#414a56',red,blue,green],['-','--','-','--']):
 v=d[d.model==name].peak.sort_values()
 a.step(v,np.arange(1,201)/2,where='post',label=name.capitalize(),color=c,ls=ls,lw=1.6)
a.axvline(50,color='#888888',ls=':',lw=1);a.set(xlabel='Peak absolute frequency deviation (mHz)',ylabel='Cumulative share (%)',ylim=(0,102));a.legend(frameon=False,loc='lower right');save(f,'distribution')
s=pd.read_csv('repro/P7/summary.csv');v=s[s.eta==.95];b=pd.read_csv('repro/P7/paired.csv').query("eta==.95 and metric=='peak'")
f,ax=p.subplots(1,3,figsize=(7.02,2.18),layout='constrained')
a=ax[0];a.axhline(0,color='grey',ls=':',lw=1)
a.errorbar(100*b.share,b['diff'],[b['diff']-b.low,b.high-b['diff']],fmt='o',ms=4,color=blue,capsize=3);a.set_title('(a) Peak change (mHz)',size=9)
for a,key,title in zip(ax[1:],['energy','soc'],['(b) Throughput (pu s)','(c) Cases at SOC limit']):
 for (e,x),c,ls,m in zip(s.groupby('eta'),[red,blue,green],['--','-',':'],['s','o','x']):
  a.plot(x.share*100,x[key],ls=ls,color=c,marker=m,ms=3,label=f'{e:.0%}')
 a.set_title(title,size=9)
ax[1].legend(frameon=False,fontsize=7)
for a in ax:a.set_xlabel('Remote allocation (%)');a.grid(axis='y',alpha=.16)
save(f,'allocation')
d=pd.read_csv('repro/P7/all.csv').query('eta==.95 and dt==.005')
v=d.pivot(index='case',columns='share',values='peak')
u=pd.read_csv('repro/P7/center.csv').pivot(index='case',columns='share',values='peak')
f,a=p.subplots(figsize=(3.35,2.23),layout='constrained')
for x,c,m,l in [(v,red,'o','Original SOC'),(u,blue,'x','50% initial SOC')]:
 y=x[.5]-x[0];a.scatter(y.index,y,c=c,marker=m,s=8,label=l,linewidths=.65)
a.legend(frameon=False,loc='upper right',fontsize=7);a.set(xlabel='Paired scenario index',ylabel='Peak change (mHz)');save(f,'tails')
print((u.sub(u[0],axis=0)).mean())

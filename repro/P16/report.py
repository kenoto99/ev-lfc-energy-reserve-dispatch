import pandas as pd, numpy as np, matplotlib.pyplot as plt
def frontier(t,k):
 a=t[['IAE',k]].values
 return [not np.any((a<=b).all(1)&(a<b).any(1)) for b in a]
for name,other in [('fine','coarse'),('confirm','repeat')]:
 d=pd.read_csv(name+'.csv');u=pd.read_csv(other+'.csv')
 assert (d[['policy','case']]==u[['policy','case']]).all().all()
 assert d.groupby('case').request.nunique().max()==1
 print(name,'flips',sum(d.hit!=u.hit),'max IAE change',abs(d.IAE-u.IAE).max())
 t=d.groupby('policy',sort=False).agg(IAE=('IAE','mean'),RMSE=('RMSE','mean'),hits=('hit','sum'),low=('low','mean'),exposed=('low',lambda x:sum(x>0)),E=('energy','mean'))
 for k in ['hits','low']: t['front_'+k]=frontier(t,k)
 t.to_csv(name+'_stats.csv')
 d.groupby(['profile','policy']).agg(IAE=('IAE','mean'),RMSE=('RMSE','mean'),hits=('hit','sum'),low=('low','mean')).to_csv(name+'_profiles.csv')
print(t.round(6).to_string())
rng=np.random.default_rng(598113)
ix=np.hstack([rng.choice(np.arange(i,480,4),(10000,120)) for i in range(4)])
rows=[]
for col in ['IAE','RMSE','hit','low']:
 p=d.pivot(index='case',columns='policy',values=col)
 for x,y in [('0.015','fixed'),('0.090','0.015'),('0.090','sigmoid'),('0.090','0.075')]:
  z=(p[x]-p[y]).values
  rows.append([col,x,y,z.mean(),*np.quantile(z[ix].mean(1),[.025,.975])])
b=pd.DataFrame(rows,columns='metric policy reference mean lo hi'.split());b.to_csv('paired.csv',index=False);print(b.head(4))
fig,axes=plt.subplots(1,2,figsize=(7.05,2.6),layout='constrained')
for ax,col,label in zip(axes,['hits','low'],['Cases reaching an SOC limit','Mean time below floor (s)']):
 for status,clr in [(False,'#a3acb5'),(True,'#007670')]:
  z=t[t['front_'+col]==status].drop(index='sigmoid',errors='ignore')
  ax.plot(z.IAE,z[col],'o-' if status else 'o',ms=4,color=clr,lw=1)
 for i,tag,offset in [('fixed','Fixed',(4,-4) if col=='hits' else (4,5)),('0.013','0.013',(4,7) if col=='hits' else (4,-14)),('0.088','0.088',(4,7))]:
  r=t.loc[i];ax.annotate(tag,(r.IAE,r[col]),xytext=offset,textcoords='offset points',fontsize=7)
 ax.set_xlabel('Mean tracking IAE (pu s)',fontsize=8);ax.set_ylabel(label,fontsize=8);ax.tick_params(labelsize=7);ax.margins(.1,.12);ax.spines[['top','right']].set_visible(False)
fig.savefig('../../front.pdf')
with open('../../tabH.tex','w') as f:
 for n in ['fixed','sigmoid','0.000','0.005','0.010','0.013','0.015','0.075','0.080','0.088','0.090','0.150']:
  x=t.loc[n];f.write(f'{n.capitalize()} & {x.IAE:.5f} & {x.RMSE*1000:.3f} & {x.hits} & {x.low:.3f}'+r'\\'+'\n')
 f.write(r'\bottomrule'+'\n')

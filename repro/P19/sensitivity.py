import numpy as np,pandas as pd
a=pd.read_csv('../P17/fine.csv').query("design=='exact'").copy()
def scores(a):
 a['minA']=np.minimum((a.minSOC-.2)*a.capacity*.95,(.8-a.maxSOC)*a.capacity/.95)
 a['hit']=a.at_limit_s>0
 for f in [25,50,75,100,125]:a['f'+str(f)]=a.minA<f/1000
 assert (a.f75==(a.low>0)).all()
 return a
a=scores(a)
cols=['hit','f25','f50','f75','f100','f125']
a['near']=(a.soc!=.5)&(a.capacity==30)
a.groupby(['model','near'])[cols].sum().to_csv('subset.csv')
print(a.groupby('model')[cols].sum())
z=a.pivot(index='case',columns='model',values='peak')
print('R88-fixed',np.quantile(z.R88-z.fixed,[0,.25,.5,.75,1]),sum(abs(z.R88-z.fixed)<1e-9))
d=scores(pd.read_csv('checks.csv'))
s=d.query('dt==0.005').copy()
t=s.groupby(['soc','capacity','model'])[cols].sum()
print(t);t.to_csv('crossed.csv')
r=d.query('dt==.0025').merge(a,on=['case','model'],validate='one_to_one')
assert len(r)==1440
stats={k:int(sum(r[k+'_x']!=r[k+'_y'])) for k in cols}
stats.update({k:abs(r[k+'_x']-r[k+'_y']).max() for k in ['peak','iae','low']})
print(stats);pd.DataFrame([stats]).to_csv('refinement.csv',index=False)
x=s.merge(a,on=['case','model','soc','capacity'],validate='one_to_one')
assert len(x)==480 and abs(x.peak_x-x.peak_y).max()<1e-8
for S,g in s.query('capacity==30 and soc!=.5').groupby('soc'):
 p=g.pivot(index='case',columns='model',values='f75').astype(int)
 print(S,(p.R88-p.R150).value_counts())
peak=a.pivot(index='case',columns='model',values='peak')
delta=peak.R88-peak.fixed
delta.to_csv('peak_delta.csv',header=['R88_minus_fixed_mHz'])
assert ((delta<-1e-9).sum(),(abs(delta)<=1e-9).sum(),(delta>1e-9).sum())==(15,222,3)
event=a.pivot(index='case',columns='model',values='f75')
assert event.R150.equals(event.sigmoid)
assert a.query('model=="R88" and near').shape[0]==78
assert not a.loc[~a.near,'f75'].any()
with open('../../tabCheck.tex','w') as f:
 for S in [.205,.5,.795]:
  for C in [30,180]:
   vals=[f'{S:.3f}',str(C)]
   for k in ['f50','f75','f100']:
    vals.append(' / '.join(str(t.loc[(S,C,m),k]) for m in ['R88','R150']))
   f.write(' & '.join(vals)+r'\\'+'\n')
 f.write(r'\bottomrule'+'\n')

from run import *
fresh=cases(598064,200)
d=pd.concat([run({'local':(.01,.025,0,.125),'hybrid':(.01,.025,.5,.125)},[(*r[:11],s,C,*r[13:]) for r in fresh],.005,.95) for s,C in it.product([.205,.5,.795],[30,180])],ignore_index=True)
d.to_csv('crossed.csv',index=False)
ix=np.random.default_rng(598066).integers(0,200,(10000,200))
rows=[]
for (s,C),v in d.groupby(['soc','capacity']):
 a=v.pivot(index='case',columns='model',values='peak')
 x=(a.hybrid-a.local).values
 rows.append([s,C,x.mean(),*np.quantile(x[ix].mean(1),[.025,.975]),*(sum(v[v.model==m].at_limit_s>0) for m in ['local','hybrid'])])
pd.DataFrame(rows,columns='soc C mean lo hi local hybrid'.split()).to_csv('crossed_stats.csv',index=False)

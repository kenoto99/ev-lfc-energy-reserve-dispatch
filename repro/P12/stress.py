from run import *
z=cases(598090,200)
g={f'{s:+d}_{k}':(.01,.025,.5,.125,.15,2,.005*s,e) for s in [-1,1] for k,e in zip(['direct','age','half','full','wide'],[-1,0,.0025,.005,.0075])}
a=run(g,z,.005,.95);b=run(g,z,.01,.95)
for d in [a,b]:
 d['viol']=d.excess>1e-12; d['hit']=d.at_limit_s>0
 assert d.mismatch.max()<1e-12 and not d[d.guard>=.005].viol.any()
a['diff']=abs(a.peak-b.peak);a['flip']=a.viol!=b.viol;a['hitflip']=a.hit!=b.hit
pd.concat([a,b]).to_csv('trials.csv',index=False)
t=a.groupby('model').agg(viol=('viol','sum'),hit=('hit','sum'),maximum=('excess','max'),peak=('peak','mean'),iae=('iae','mean'),q=('scheduled','sum'),r=('requested','sum'),diff=('diff','max'),flip=('flip','sum'),hitflip=('hitflip','sum'))
t['ret']=100*t.q/t.r;t.to_csv('summary.csv');print(t.drop(columns=['q','r']).round(5).to_string())

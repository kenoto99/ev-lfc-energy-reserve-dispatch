from run import *
from linear import rho
g={str(s):(.01,.025,s,.125) for s in [0,.1,.15,.2,.3,.4,.5]}
a=cases(598062,200)
v=pd.concat([run(g,a,h,e) for h in [.01,.005] for e in [.9,.95,1]],ignore_index=True)
v['residual']=abs((v.soc-v.endSOC)*v.capacity-((v.effort+v.actualE)/v.eta-(v.effort-v.actualE)*v.eta)/2)
v.to_csv('all.csv',index=False)
w=v[v.dt==.005].copy();w['diff']=abs(w.peak.values-v[v.dt==.01].peak.values)
z=w[w.eta==1].rename(columns={'T':'Tsec'})
w['rho']=np.tile([rho(r,float(r.db==0)) for r in z.itertuples()],3)
w.groupby(['eta','share']).agg(mean=('peak','mean'),above=('peak',lambda x:sum(x>50)),iae=('iae','mean'),energy=('effort','mean'),soc=('at_limit_s',lambda x:sum(x>0)),passed=('rho',lambda x:sum(x<1)),diff=('diff','max'),balance=('residual','max')).to_csv('summary.csv')

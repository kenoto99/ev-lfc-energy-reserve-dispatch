from run import *
z=cases(598080,200)
g={name:(.01,.025,s,.125,b,0,0,0) for name,s,b in [('local',0,-1),('fixed',.5,-1),('exact',.5,.15)]}
for age in [0,2]:
 for bias in [-.005,0,.005]:
  if not age and not bias:continue
  for guard in [0,1]:
   g[f'a{age}b{bias}g{guard}']=(.01,.025,.5,.125,.15,age,bias,guard)
a=run(g,z,.005,.95);a.to_csv('trial.csv',index=False)
v=run(g,z,.01,.95)
a['diff']=abs(a.peak-v.peak)
assert a.mismatch.max()<1e-12 and a[a.guard==1].excess.max()<1e-12
s=a.groupby('model').agg(peak=('peak','mean'),iae=('iae','mean'),energy=('effort','mean'),hits=('at_limit_s',lambda x:sum(x>0)),viol=('excess',lambda x:sum(x>1e-12)),q=('scheduled','sum'),ref=('requested','sum'),err=('diff','max'))
s['ret']=s.q/s.ref
s.to_csv('policies.csv')

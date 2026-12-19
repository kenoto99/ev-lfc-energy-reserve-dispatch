from run import *
z=cases(598070,300)
models={name:(.01,.025,s,.125,b) for name,s,b in [('local',0,-1),('fixed15',.15,-1),('fixed50',.5,-1),('cap',.5,0),('low',.5,.075),('reserve',.5,.15),('high',.5,.30)]}
w=run(models,z,.005,.95)
v=run(models,z,.01,.95)
w['diff']=abs(v.peak-w.peak)
assert w.mismatch.max()<1e-12 and w.excess.max()<1e-12
w.to_csv('out.csv',index=False)
a=w.groupby('model').agg(peak=('peak','mean'),worst=('peak','max'),above=('peak',lambda x:sum(x>50)),iae=('iae','mean'),energy=('effort','mean'),hits=('at_limit_s',lambda x:sum(x>0)),issued=('scheduled','sum'),request=('requested','sum'),changed=('clips',lambda x:sum(x>0)),diff=('diff','max'))
a['fraction']=a.issued/a.request
a.to_csv('report.csv')

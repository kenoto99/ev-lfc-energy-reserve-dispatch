from run import *
z=cases(598072,200)
z=[(*r[:11],.201 if i%2==0 else .799,30,*r[13:]) for i,r in enumerate(z)]
models={n:(.01,.025,s,.125,b) for n,s,b in [('local',0,-1),('fixed50',.5,-1),('reserve',.5,.15)]}
w=run(models,z,.005,.95)
w.to_csv('stress.csv',index=False)
print(w.groupby('model').agg(peak=('peak','mean'),hits=('at_limit_s',lambda x:sum(x>0)),energy=('effort','mean'),iae=('iae','mean')))

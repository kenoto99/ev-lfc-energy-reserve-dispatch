from run import *
from linear import rho
from types import SimpleNamespace
def rec(z,g):
 T,d,a,b,db,rate,te,load,kind,sensor=z[:10]
 return SimpleNamespace(Tsec=T,delay=d,m1=a,m2=b,db=db,tev=te,sensor=sensor,kp=g[0],ki=g[1],share=g[2],local=g[3])
z=cases(598060,200)[78];rows=[]
for name,g in [('base',(.01,.025,0,0)),('remote',(.01,.025,.15,0)),('local',(.01,.025,0,.125)),('both',(.01,.025,.15,.125))]:
 r=rec(z,g)
 for t,s in it.product([2,3,4],[0,1]):
  r.Tsec=t;rows.append([name,t,s,rho(r,s)])
pd.DataFrame(rows,columns=['model','T','slope','rho']).to_csv('case78.csv',index=False)
rows=[]
for k,i in [(.9453,.81),(.9453,.83),(.01,.025)]:
 for n,z in enumerate(cases(598062,200)):
  r=rec(z,(k,i,.2,0));r.delay=1
  rows.append([k,i,n,rho(r,float(r.db==0)),rho(r,1)])
pd.DataFrame(rows,columns=['kp','ki','case','rho','full']).to_csv('transfer.csv',index=False)

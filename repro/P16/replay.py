import sys
confirm="--confirm" in sys.argv
import numpy as np,pandas as pd
rng=np.random.default_rng(598112 if confirm else 598110)
N=480; T=2; eta=.95
labels=['fixed','sigmoid']+[f'{i/1000:.3f}' for i in [0,5,10,15,20,25,30,40,50,60,75,90,100,125,150,200,250,300]]
if confirm:labels=['fixed','sigmoid']+[f'{i/1000:.3f}' for i in [0,5,10,11,12,13,14,15,20,75,76,78,80,82,84,86,88,90,100,150]]
B=np.array([0,0]+list(map(float,labels[2:])))
typ=np.arange(N)%4
def draw(a):return rng.choice(a,N)[:,None]
S=draw([.205,.5,.795]);C=draw([30.,180.]);tau=draw([.5,2.]);avail=draw([.05,.25,.75,1]);te=rng.uniform(.08,.16,(N,1))
sign=draw([-1,1]);amp=rng.uniform(.004,.012,(N,1))
R=np.zeros((N,90));w=rng.standard_normal(R.shape)
for k in range(6,90):
 z=k-6
 R[:,k]=np.select([typ==0,typ==1,typ==2],[1,1 if z<42 else -1,np.sin(2*np.pi*z/20)],np.clip(.85*R[:,k-1]+.35*w[:,k],-1,1))
R*=amp*sign
pd.DataFrame(R).to_csv(('confirm_' if confirm else '')+'commands.csv',index=False)
def simulate(dt):
 s=np.broadcast_to(S,(N,len(B))).copy();e=np.zeros_like(s);q=e.copy();target=e.copy()
 loss=e.copy();sq=e.copy();energy=e.copy();low=e.copy();inuse=e.copy();hits=np.zeros_like(s,dtype=bool)
 h=round(T/dt);lag=np.rint(tau/dt).astype(int);beta=-np.expm1(-dt/te)
 pending=e.copy();queued=target.copy()
 for n in range(round(180/dt)):
  k,r=divmod(n,h)
  if r==0 or r==round(.5/dt):
   mask=(lag%h==r);q=np.where(mask,pending,q);target=np.where(mask,queued,target)
  if r==0:
   queued=R[:,k:k+1]
   A=np.where(queued>=0,(s-.2)*C*eta,(.8-s)*C/eta)
   pending=np.sign(queued)*np.minimum(abs(queued),np.maximum(A-B,0)/(T+tau))
   pending[:,0]=queued[:,0]
   z=np.where(queued[:,0]>=0,s[:,1],1-s[:,1])
   pending[:,1]=queued[:,0]*np.where(z>=.8,1,1/(1+np.exp(-10*(z-.5)/np.where(z<.5,.4,.3))))
   assert np.max(abs(pending[:,2:])*(T+tau)-np.maximum(A[:,2:]-B[2:],0))<1e-12
  cap=.1*avail if 45<=n*dt<120 else .1
  u=np.clip(q,-cap,cap)
  u=np.where(((s<=.2)&(u>0))|((s>=.8)&(u<0)),0,u)
  e=np.clip(e+beta*(u-e),-cap,cap)
  e=np.clip(e,-(.8-s)*C/(dt*eta),(s-.2)*C*eta/dt)
  s=np.clip(s-dt*np.maximum(e/eta,e*eta)/C,.2,.8)
  err=e-target;loss+=abs(err)*dt;sq+=err**2*dt;energy+=abs(e)*dt
  hits|=(s<=.20000001)|(s>=.79999999)
  low+=dt*(np.minimum((s-.2)*C*eta,(.8-s)*C/eta)<.075)
  inuse+=dt*abs(target)
 assert np.allclose(inuse[:,0],2*abs(R).sum(1)-tau[:,0]*abs(R[:,-1]))
 out=[]
 for i,m in enumerate(labels):
  out.append(pd.DataFrame(dict(policy=m,case=np.arange(N),profile=typ,soc=S[:,0],C=C[:,0],delay=tau[:,0],avail=avail[:,0],te=te[:,0],IAE=loss[:,i],RMSE=np.sqrt(sq[:,i]/180),energy=energy[:,i],hit=hits[:,i].astype(int),low=low[:,i],request=inuse[:,i])))
 return pd.concat(out,ignore_index=True)
if __name__=='__main__':
 for dt,name in ([(.005,'confirm'),(.01,'repeat')] if confirm else [(.01,'fine'),(.02,'coarse')]):
  d=simulate(dt);d.to_csv(name+'.csv',index=False);print(d.groupby('policy',sort=False).agg({'IAE':'mean','RMSE':'mean','hit':'sum','low':'mean'}),flush=True)

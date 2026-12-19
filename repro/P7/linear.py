import numpy as np,pandas as pd
from scipy.linalg import expm
from functools import lru_cache
@lru_cache(None)
def step(a,b,te,slope):
 A=np.zeros((11,11))
 for i,m in enumerate([a,b]):
  A[i,[i,2,5+i]]=[-1/120,2*i-1,1];A[3+i,[i,3+i,8+i]]=[-slope/2.4,-1,1];A[3+i]/=.08
  A[5+i,[3+i,5+i]]=np.array([1,-1])/.3
 A[0,7]=1;A[0]*=6/a;A[1]*=6/b
 A[2,:2]=2*np.pi*.0866*np.array([1,-1]);A[7,[7,10]]=np.array([-1,1])/te
 return expm(A*.1)[:8]
def rho(r,slope):
 X=np.eye(14);x=X[:8];hist=list(X[11:])
 ace=np.array([.425*x[0]+x[2],.425*x[1]-x[2]])
 j=X[8:10]+r.Tsec*ace;u,h=-r.kp*ace-r.ki*j
 P=step(r.m1,r.m2,r.tev,slope)
 for k in range(round(r.Tsec*10)):
  loc=-r.local*([x[0]]+hist)[round(r.sensor*10)]
  hist=[x[0]]+hist[:2]
  e=X[10] if k<round(10*r.delay) else r.share*u
  x=P@np.vstack((x,(1-r.share)*u,h,e+loc))
 return max(abs(np.linalg.eigvals(np.vstack((x,j,r.share*u,*hist)))))

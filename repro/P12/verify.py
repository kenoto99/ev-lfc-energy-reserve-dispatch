from run import *
from scipy.linalg import expm
# Piecewise affine continuous plant with sampled commands
def check(L,e,tau):
 h=.005; C=30; eta=.95; start=.207 if L>0 else .793
 p=[.01,.025,.5,.125,0,3,tau,1,1,0,1,.12,L,0,h,0,0,start,C,1,7,eta,.15,2,np.sign(L)*.005,e]
 o=sim(p)
 M=np.zeros((12,12))
 for i,k in enumerate([-1,1]):
  M[i,[i,2,5+i]]=[-.05,6*k,6]
  M[3+i,[i,3+i,8+i]]=np.array([-1/2.4,-1,1])/.08
  M[5+i,[3+i,5+i]]=np.array([1,-1])/.3
 M[0,[7,10]]=[6,-6];M[2,:2]=2*np.pi*.0866*np.array([1,-1]);M[7,[7,11]]=np.array([-1,1])/.12
 F=expm(h*M);x=np.zeros(12);J=np.zeros(2);soc=[start];pending=remote=peak=order=excess=0
 for n in range(36000):
  if n%600==round(tau/h)%600:remote=pending
  if n%600==0:
   A=.425*x[:2]+[x[2],-x[2]];J+=3*A;x[8:10]=-.01*A-.025*J
   ref=x[8]/2;age=[0,1,2,1][n//600%4];m=min(.8,max(.2,soc[max(0,n-age*200)]+p[24]))
   coef=C*(eta if ref>=0 else 1/eta)
   room=lambda v:v-.2 if ref>=0 else .8-v
   budget=lambda v:max(0,v*coef-.15)
   pending=np.sign(ref)*min(abs(ref),.1,budget(room(m)-e-age*.1/(C*eta))/(3+tau))
   excess=max(excess,(3+tau)*abs(pending)-budget(room(soc[-1])))
   x[8]-=pending;order+=3*abs(pending)
  if n%20==0:local=-x[0]/8
  x[10]=L if n>=2400 else 0;x[11]=local+remote
  assert abs(x[11])<.1 and max(abs(x[3:5]-x[5:7]))<.3
  x=F@x;peak=max(peak,1000*abs(x[0]),1000*abs(x[1]))
  soc.append(soc[-1]-h*max(x[7]*eta,x[7]/eta)/C)
 assert min(soc)>.2 and max(soc)<.8 and o[9]==0
 return [L,e,tau,*np.abs(np.array([peak,soc[-1],order,excess])-np.array(o)[[0,14,15,19]]),order,excess]
d=pd.DataFrame([check(l,e,tau) for tau in [.5,3] for l in [-.008,.008] for e in [.0025,.005]],columns='load bound delay peak_err endSOC_err scheduled_err excess_err order excess'.split())
print(d.to_string(index=False));d.to_csv('verify.csv',index=False)
assert (d.iloc[:,3:7].max().values < [4e-9,1e-12,3e-12,3e-12]).all()

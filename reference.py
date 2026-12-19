from scipy.optimize import root
import numpy as np,pandas as pd
def char(s,k,i,tie):
 G=(1+2*s)/((1+.2*s)*(1+.3*s)*(1+12*s))
 return 8.8*s+1+tie/s+11*G+(21+tie/s)*(k+i/s)*(.8*G+.2*np.exp(-s)/(1+.1*s))
rows=[]
for tie in [0,.2,.4*np.pi]:
 for k in [.7453,.8453,.9453]:
  vals=[]
  def f(x):
   z=char(complex(*x),k,.81,tie);return [z.real,z.imag]
  for y in np.geomspace(.005,20,80):
   r=root(f,[0,y])
   if np.linalg.norm(r.fun)<1e-7:vals.append(complex(*r.x))
  z=max(vals,key=lambda x:x.real)
  rows.append([tie,k,z.real,abs(z.imag),abs(char(z,k,.81,tie))])
pd.DataFrame(rows,columns='tie kp real imag residual'.split()).to_csv('roots.csv',index=False)
def crossing(x):
 z=char(1j*x[1],x[0],.81,.4*np.pi)
 return [z.real,z.imag]
q=root(crossing,[.8453,1.126]);assert np.linalg.norm(q.fun)<1e-8
print(q.x)

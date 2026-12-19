from pathlib import Path
import sys,ctypes as ct,numpy as np,pandas as pd
from multiprocessing import Pool
lib=ct.CDLL('./plant.so');lib.sim.restype=None
def task(x):
 case,model,p,S,C,h=x
 v=list(p);v[14]=h;v[17]=S;v[18]=C
 o=(ct.c_double*21)();lib.sim((ct.c_double*26)(*v),o)
 assert o[17]<1e-12 and o[19]<1e-12
 return [case,model,S,C,h,o[0],o[2],o[4],o[7],o[8],o[10],o[20],o[15],o[16]]
if __name__=='__main__':
 a=pd.read_csv('../P17/fine.csv').query('design=="exact"')
 jobs=[]
 for _,r in a.iterrows():
  p=r.loc['kp':'guard'].tolist()
  jobs.append((r['case'],r.model,p,r.soc,r.capacity,.0025))
  if r.model in ['R88','R150']:
   for S in [.205,.5,.795]:
    for C in [30,180]:jobs.append((r['case'],r.model,p,S,C,.005))
 with Pool(6) as pool: d=pd.DataFrame(pool.map(task,jobs,chunksize=10),columns='case model soc capacity dt peak iae effort minSOC maxSOC at_limit_s low scheduled requested'.split())
 d.to_csv('checks.csv',index=False)

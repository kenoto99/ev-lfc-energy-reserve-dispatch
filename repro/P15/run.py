import ctypes as c,numpy as np,pandas as pd,itertools as it
lib=c.CDLL('./plant.so');lib.sim.restype=None
def sim(p,base):
 o=(c.c_double*24)();lib.sim((c.c_double*26)(*p),o,base);return list(o[:24])
def cases(seed,n):
 r=np.random.default_rng(seed);q=r.choice;u=r.uniform
 return [(q([2,3,4]),q([.2,.5,2]),*u(.75,1.25,2),q([0,.005,.01]),q([.0017,.003]),u(.08,.16),u(.004,.012)*q([-1,1]),q(4),q([0,.1,.2,.3]),q([0,.002,.005]),q([.205,.5,.795]),q([30,180]),q([.05,.25,.75,1]),int(r.integers(1,2**31))) for _ in range(n)]
def run(models,cases,h,eta):
 rows=[]
 for ix,z in enumerate(cases):
  base=(c.c_double*(2*round(180/h)))()
  for name,g in models.items():
   p=(*g[:4],0,*z[:9],h,*z[9:],eta,*g[4:])
   rows.append([name,ix,*p,*sim(p,base)])
 d=pd.DataFrame(rows,columns='model case kp ki share local aw T delay m1 m2 db rate tev load profile dt sensor noise soc capacity avail seed eta reserve age bias guard peak tail iae evpeak effort peak1 freezes minSOC maxSOC projected_s at_limit_s cap_s rawE actualE endSOC scheduled requested mismatch clips excess service target tracking use'.split())
 assert np.isfinite(d.iloc[:,1:].values).all() and d.minSOC.min()>=.2 and d.maxSOC.max()<=.8
 d['loss']=d.peak/50+d['tail']/10+d.iae
 return d

from run import *
from multiprocessing import Pool
def task(arg):
 name,age,bias,z,h,i=arg
 models={m:(.01,.025,.5,.125,b,age,bias,flag) for m,b,flag in [('fixed',-1,0),('sigmoid',-1,2)]+[(f'R{b}',b/1000,1) for b in [13,75,88,150]]}
 d=run(models,z,h,.95);d['case']+=i;d['design']=name
 return d
if __name__=='__main__':
 z=cases(598120,240)
 full=[(*r[:13],1.,r[14]) for r in z]
 edge=[(*r[:11],.203 if i%2==0 else .797,30,r[13],r[14]) for i,r in enumerate(z)]
 configs=[('exact',0,0,z),('plus',2,.005,z),('minus',2,-.005,z),('full',0,0,full),('edge',0,0,edge)]
 with Pool(6) as p:
  for h,file in [(.005,'fine'),(.01,'coarse')]:
   d=pd.concat(p.map(task,[(name,a,b,x[i:i+10],h,i) for name,a,b,x in configs for i in range(0,len(z),10)],chunksize=1),ignore_index=True)
   assert d.excess.max()<1e-12 and d.mismatch.max()<1e-12
   d.to_csv(file+'.csv',index=False)
   print(file,len(d),flush=True)

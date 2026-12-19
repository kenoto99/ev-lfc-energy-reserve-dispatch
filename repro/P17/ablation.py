from experiment import *
def ablate(arg):
 name,x,h,i,local=arg
 m={f'R{b}':(.01,.025,.5,local,b/1000,0,0,1) for b in [13,75,88,150]}
 d=run(m,x,h,.95);d['case']+=i;d['design']=name
 return d
if __name__=='__main__':
 z=cases(598120,240)
 configs=[('off',z,0),('short',[(r[0],.2,*r[2:]) for r in z],.125),('long',[(r[0],2,*r[2:]) for r in z],.125)]
 with Pool(6) as p:
  d=pd.concat(p.map(ablate,[(n,x[i:i+10],h,i,g) for n,x,g in configs for h in [.005,.01] for i in range(0,240,10)],chunksize=1),ignore_index=True)
  d.to_csv('ablation.csv',index=False)

from run import *
from multiprocessing import Pool
def cfg(a,b=.15,g=0):return (.01,.025,a,.125,b,0,0,g)
base={'local':cfg(0,-1),'sigmoid':cfg(.5,-1,2)}
def worker(args):
 models,z,h,offset=args
 d=run(models,z,h,.95);d['case']+=offset
 return d
def trials(m,z,h):
 assert list(m)[0]=='local'
 with Pool(5) as p:d=pd.concat(p.map(worker,[(m,z[i:i+10],h,i) for i in range(0,len(z),10)]),ignore_index=True)
 assert d.groupby('case').target.nunique().max()==1 and d.service.le(d.target+1e-10).all() and d.mismatch.max()<1e-12
 d['hits']=(d.at_limit_s>0).astype(int)
 return d
if __name__=='__main__':
 metrics=['effort','service','use']
 z=cases(598100,100)
 a=trials({**base,**{f'g{i}':cfg(i/40) for i in range(1,21)}},z,.01)
 a.to_csv('cal.csv',index=False)
 t=a.groupby('model')[metrics+['share']].mean().sort_values('share')
 t.to_csv('grid.csv')
 m=base.copy()
 for k in metrics:
  y=t[t.index.str.startswith('g')]; x=y.loc[(y[k]-t.loc['sigmoid',k]).abs().idxmin(),'share']
  print(k,x,flush=True);m[k]=cfg(x)
 x=m['service'][2]
 for b in [0,.075,.30]:m['B'+str(b)]=cfg(x,b)
 m['nominal']=cfg(.5);m['fixed']=cfg(x,-1)
 for h,n in [(.005,'test'),(.01,'coarse')]:
  d=trials(m,cases(598101,240),h);d.to_csv(n+'.csv',index=False)
  print(d.groupby('model')[['share','peak','iae','effort','service','use','hits']].mean().to_string(),flush=True)

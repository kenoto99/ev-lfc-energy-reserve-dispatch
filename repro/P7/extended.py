from pathlib import Path
from run import *
import subprocess
def trace():
 src=Path('plant.cpp').read_text().replace('o[15+n/lround(.02/dt)]=x[0];','{int z=15+4*(n/lround(.02/dt)); o[z]=x[0];o[z+1]=x[1];o[z+2]=x[7];o[z+3]=soc;}')
 Path('record.cpp').write_text(src)
 subprocess.run('g++ -O3 -std=c++17 -shared -fPIC record.cpp -o record.so'.split(),check=True)
 f=c.CDLL('./record.so').sim; f.restype=None
 rows=[]
 for case in [58,196]:
  for share in [0,.15,.5]:
   for start in [.205,.5]:
    z=list(cases(598062,200)[case]);z[11]=start
    h=.005;p=(.01,.025,share,.125,0,*z[:9],h,*z[9:],.95)
    o=(c.c_double*36015)();f((c.c_double*22)(*p),o)
    assert abs(o[0]-sim(p)[0])<1e-10
    a=pd.DataFrame(np.array(o[15:]).reshape(-1,4),columns=['f1','f2','ev','soc'])
    rows.append(a.assign(time=np.arange(9000)*.02+h,case=case,share=share,start=start))
 pd.concat(rows).to_csv('trace.csv',index=False)
trace()
models={str(s):(.01,.025,s,.125) for s in [0,.15,.5]}
orig=cases(598062,200)
fresh=cases(598064,200)
out=[]
for tag,Z,h in [('refine',orig,.0025),('fresh',fresh,.005),('middle',[(*r[:11],.5,*r[12:]) for r in fresh],.005)]:
 out.append(run(models,Z,h,.95).assign(group=tag))
pd.concat(out).to_csv('extra.csv',index=False)

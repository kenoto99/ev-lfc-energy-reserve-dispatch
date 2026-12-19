"""P20: sensitivity of the adapted sigmoid to its slope coefficient (5, 10, 20).
Run from repro/P20 after P17 has produced fine.csv. Needs g++ (C++17), numpy, pandas.
It rebuilds ../P17/plant.cpp with the slope constant replaced, reruns the 240 exact-telemetry
reference draws of Experiment I (seed 598120, 5 ms, eta 0.95, sigmoid policy), checks that slope 10
reproduces the archived sigmoid rows, and writes slope_summary.csv, slope_paired.csv and ../../tabSlope.tex.
Paired intervals use the resampling indices of the main contrasts (seed 598121, 10,000 resamples)."""
import ctypes as c, os, subprocess, numpy as np, pandas as pd
here=os.path.dirname(os.path.abspath(__file__)); P17=os.path.join(here,'..','P17')
code=open(os.path.join(P17,'plant.cpp')).read(); tag='exp(-10*(z-.5)'
assert code.count(tag)==1
def cases(seed,n):  # identical to P17/run.py
    r=np.random.default_rng(seed);q=r.choice;u=r.uniform
    return [(q([2,3,4]),q([.2,.5,2]),*u(.75,1.25,2),q([0,.005,.01]),q([.0017,.003]),u(.08,.16),u(.004,.012)*q([-1,1]),q(4),q([0,.1,.2,.3]),q([0,.002,.005]),q([.205,.5,.795]),q([30,180]),q([.05,.25,.75,1]),int(r.integers(1,2**31))) for _ in range(n)]
z=cases(598120,240)
names='peak tail iae evpeak effort peak1 freezes minSOC maxSOC projected_s at_limit_s cap_s rawE actualE endSOC scheduled requested mismatch clips excess low'.split()
def run(slope):
    d=os.path.join(here,f's{slope}');os.makedirs(d,exist_ok=True)
    open(d+'/plant.cpp','w').write(code.replace(tag,f'exp(-{slope}*(z-.5)'))
    subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared',d+'/plant.cpp','-o',d+'/plant.so'],check=True)
    lib=c.CDLL(d+'/plant.so');lib.sim.restype=None;g=(.01,.025,.5,.125,-1,0,0,2);rows=[]
    for i,zz in enumerate(z):
        p=(*g[:4],0,*zz[:9],.005,*zz[9:],.95,*g[4:]);o=(c.c_double*21)();lib.sim((c.c_double*26)(*p),o);rows.append([i]+list(o[:21]))
    return pd.DataFrame(rows,columns=['case']+names)
sig={s:run(s) for s in (5,10,20)}
arch=pd.read_csv(os.path.join(P17,'fine.csv'));ex=arch[arch.design=='exact']
get=lambda m:ex[ex.model==m].sort_values('case').reset_index(drop=True)
a=get('sigmoid');assert np.abs(sig[10].peak.values-a.peak.values).max()<1e-9 and np.abs(sig[10].effort.values-a.effort.values).max()<1e-9
ix=np.random.default_rng(598121).integers(0,240,(10000,240))
def ci(v):q=np.quantile(v[ix].mean(1),[.025,.975]);return v.mean(),q[0],q[1]
R={'R88':get('R88'),'R150':get('R150')};S=[];P=[];T=[]
for s,d in sig.items():
    S.append(dict(slope=s,peak=d.peak.mean(),iae=d.iae.mean(),throughput=d.effort.mean(),retention=100*d.scheduled.sum()/d.requested.sum(),hits=int((d.at_limit_s>0).sum()),below_floor=int((d.low>0).sum())))
    for rn,r in R.items():
        for met in ('peak','iae','effort'):P.append([rn,s,met,*ci((r[met]-d[met]).values)])
    dp=[x for x in P if x[0]=='R88' and x[1]==s and x[2]=='peak'][0][3:];dj=[x for x in P if x[0]=='R88' and x[1]==s and x[2]=='iae'][0][3:]
    f=lambda x,n:f'{x:.{n}f}'.replace('-','$-$');r=S[-1]
    T.append(f"{s} & {f(r['peak'],3)} & {f(r['iae'],4)} & {f(r['throughput'],4)} & {f(r['retention'],1)} & {r['hits']}/{r['below_floor']} & {f(dp[0],3)} [{f(dp[1],3)}, {f(dp[2],3)}] & {f(dj[0],5)} [{f(dj[1],5)}, {f(dj[2],5)}]"+r'\\')
pd.DataFrame(S).to_csv(os.path.join(here,'slope_summary.csv'),index=False)
pd.DataFrame(P,columns='reserve slope metric mean_diff lo hi'.split()).to_csv(os.path.join(here,'slope_paired.csv'),index=False)
open(os.path.join(here,'..','..','tabSlope.tex'),'w').write('\n'.join(T)+'\n'+r'\bottomrule'+'\n')
print(pd.DataFrame(S).round(4).to_string(index=False))

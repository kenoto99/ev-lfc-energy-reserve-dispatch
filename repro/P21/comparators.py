"""P21: two further comparators on the 240 exact-telemetry draws of Experiment I (seed 598120, 5 ms, eta 0.95).
Comparators were fixed before running: hard SOC threshold at 0.30 and at 0.40 (gain 0 below, 1 above, in the
same z = SOC for discharge, 1-SOC for charge used by the sigmoid) and a linear ramp from 0 at z=0.20 to 1 at z=0.50.
Run from repro/P21 after P17 has produced fine.csv. Needs g++ (C++17), numpy, pandas. Same plant, draws and
resampling indices (seed 598121, 10,000 resamples) as P17 and P20. Writes comp_summary.csv, comp_paired.csv and ../../tabComp.tex."""
import ctypes as c, os, subprocess, numpy as np, pandas as pd
here=os.path.dirname(os.path.abspath(__file__)); P17=os.path.join(here,'..','P17')
code=open(os.path.join(P17,'plant.cpp')).read(); tag='1/(1+exp(-10*(z-.5)/(z<.5?.4:.3)))'
assert code.count(tag)==1
VAR={'sigmoid10':tag,'hard0.30':'(z>=.3?1.:0.)','hard0.40':'(z>=.4?1.:0.)','ramp0.20-0.50':'fmin(1.,fmax(0.,(z-.2)/.3))'}
def cases(seed,n):  # identical to P17/run.py
    r=np.random.default_rng(seed);q=r.choice;u=r.uniform
    return [(q([2,3,4]),q([.2,.5,2]),*u(.75,1.25,2),q([0,.005,.01]),q([.0017,.003]),u(.08,.16),u(.004,.012)*q([-1,1]),q(4),q([0,.1,.2,.3]),q([0,.002,.005]),q([.205,.5,.795]),q([30,180]),q([.05,.25,.75,1]),int(r.integers(1,2**31))) for _ in range(n)]
z=cases(598120,240)
names='peak tail iae evpeak effort peak1 freezes minSOC maxSOC projected_s at_limit_s cap_s rawE actualE endSOC scheduled requested mismatch clips excess low'.split()
def run(k,expr):
    dd=os.path.join(here,'b_'+k);os.makedirs(dd,exist_ok=True)
    open(dd+'/plant.cpp','w').write(code.replace(tag,expr))
    subprocess.run(['g++','-std=c++17','-O3','-fPIC','-shared',dd+'/plant.cpp','-o',dd+'/plant.so'],check=True)
    lib=c.CDLL(dd+'/plant.so');lib.sim.restype=None;g=(.01,.025,.5,.125,-1,0,0,2);rows=[]
    for i,zz in enumerate(z):
        p=(*g[:4],0,*zz[:9],.005,*zz[9:],.95,*g[4:]);o=(c.c_double*21)();lib.sim((c.c_double*26)(*p),o);rows.append([i]+list(o[:21]))
    return pd.DataFrame(rows,columns=['case']+names)
D={k:run(k,e) for k,e in VAR.items()}
arch=pd.read_csv(os.path.join(P17,'fine.csv'));ex=arch[arch.design=='exact']
get=lambda m:ex[ex.model==m].sort_values('case').reset_index(drop=True)
a=get('sigmoid');assert np.abs(D['sigmoid10'].peak.values-a.peak.values).max()<1e-9 and np.abs(D['sigmoid10'].effort.values-a.effort.values).max()<1e-9
ix=np.random.default_rng(598121).integers(0,240,(10000,240))
def ci(v):q=np.quantile(v[ix].mean(1),[.025,.975]);return v.mean(),q[0],q[1]
R={'R88':get('R88'),'R150':get('R150')};S=[];P=[];T=[]
for k,d in D.items():
    S.append(dict(comparator=k,peak=d.peak.mean(),iae=d.iae.mean(),throughput=d.effort.mean(),retention=100*d.scheduled.sum()/d.requested.sum(),hits=int((d.at_limit_s>0).sum()),below_floor=int((d.low>0).sum())))
    for rn,r in R.items():
        for met in ('peak','iae','effort'):P.append([rn,k,met,*ci((r[met]-d[met]).values)])
    dp=[x for x in P if x[0]=='R88' and x[1]==k and x[2]=='peak'][0][3:];dj=[x for x in P if x[0]=='R88' and x[1]==k and x[2]=='iae'][0][3:]
    f=lambda x,n:f'{x:.{n}f}'.replace('-','$-$');r=S[-1]
    if k not in ('sigmoid10','hard0.40'):  # hard0.40 is identical to hard0.30 on these draws (initial SOC is 0.205, 0.5 or 0.795)
        T.append(f"{k.replace('hard','Threshold ').replace('ramp','Ramp ').replace('-','--')} & {f(r['peak'],3)} & {f(r['iae'],4)} & {f(r['throughput'],4)} & {f(r['retention'],1)} & {r['hits']}/{r['below_floor']} & {f(dp[0],3)} [{f(dp[1],3)}, {f(dp[2],3)}] & {f(dj[0],5)} [{f(dj[1],5)}, {f(dj[2],5)}]"+r'\\')
pd.DataFrame(S).to_csv(os.path.join(here,'comp_summary.csv'),index=False)
pd.DataFrame(P,columns='reserve comparator metric mean_diff lo hi'.split()).to_csv(os.path.join(here,'comp_paired.csv'),index=False)
open(os.path.join(here,'..','..','tabComp.tex'),'w').write('\n'.join(T)+'\n'+r'\bottomrule'+'\n')
print(pd.DataFrame(S).round(4).to_string(index=False))
print(pd.DataFrame(P,columns='reserve comparator metric mean_diff lo hi'.split()).round(5).to_string(index=False))
for m in ('R88','R150'):
    r=R[m];print(m,'peak',round(r.peak.mean(),4),'iae',round(r.iae.mean(),5),'thr',round(r.effort.mean(),4),'ret',round(100*r.scheduled.sum()/r.requested.sum(),1),'hits',int((r.at_limit_s>0).sum()),'low',int((r.low>0).sum()))

"""P23: Experiment J, generator workload and service-matched comparison (main article, Section 4.6; Supplement S8).

Run from repro/P23 with GNU g++:
    g++ -std=c++17 -O3 -fPIC -shared plant_workload.cpp -o plant.so && python workload.py
plant_workload.cpp is the P17 plant with added generator outputs and the P21 threshold and ramp policies.
Outputs: calibration.csv, summary.csv, paired.csv, trials.csv.gz (rounded to 10 significant digits).
"""
import ctypes as c
from multiprocessing import Pool
import numpy as np, pandas as pd
lib = c.CDLL('./plant.so'); lib.sim.restype = None
COL = ('model case kp ki share local aw T delay m1 m2 db rate tev load profile dt sensor noise soc capacity avail seed eta reserve age bias guard '
       'peak tail iae evpeak effort peak1 freezes minSOC maxSOC projected_s at_limit_s cap_s rawE actualE endSOC scheduled requested mismatch clips excess low '
       'Ju1 Ju2 Jy1 Jy2 Eg1 Eg2 rmax1 rmax2 tr1 tr2 r95_1 r95_2 ace1 ace2').split()

def sim(p):
    o = (c.c_double*35)(); lib.sim((c.c_double*26)(*p), o); return list(o)

def cases(seed, n, continuous=False):
    r = np.random.default_rng(seed); q = r.choice; u = r.uniform
    return [(q([2, 3, 4]), q([.2, .5, 2]), *u(.75, 1.25, 2), q([0, .005, .01]), q([.0017, .003]), u(.08, .16), u(.004, .012)*q([-1, 1]), q(4),
             q([0, .1, .2, .3]), q([0, .002, .005]), (u(.2, .8) if continuous else q([.205, .5, .795])),
             (q([30, 60, 120, 180]) if continuous else q([30, 180])), q([.05, .25, .75, 1]), int(r.integers(1, 2**31))) for _ in range(n)]

def P(share, g, B, flag): return (.01, .025, share, g, B, 0, 0, flag)
POL = {'gen_only': P(0, 0, -1, 0), 'local': P(0, .125, -1, 0), 'fixed': P(.5, .125, -1, 0), 'sigmoid': P(.5, .125, -1, 2),
       'threshold': P(.5, .125, -1, 3), 'ramp': P(.5, .125, -1, 4), **{f'R{b}': P(.5, .125, b/1000, 1) for b in (13, 75, 88, 150)}}

def job(a):
    n, g, z, h = a
    return [[n, ix, *(p := (*g[:4], 0, *v[:9], h, *v[9:], .95, *g[4:])), *sim(p)] for ix, v in enumerate(z)]

def run(M, z, h=.005):
    with Pool() as pool: rows = sum(pool.map(job, [(n, g, z, h) for n, g in M.items()], chunksize=1), [])
    d = pd.DataFrame(rows, columns=COL)
    for k in ('Ju', 'Jy', 'Eg', 'tr'): d[k] = d[k+'1'] + d[k+'2']
    d['hit'] = (d.at_limit_s > 0).astype(int); d['floor'] = (d.low > 0).astype(int); return d

if __name__ == '__main__':
    z0 = cases(598120, 240)
    ref = pd.read_csv('../P17/fine.csv'); ref = ref[(ref.design == 'exact') & (ref.model == 'R88')].set_index('case')
    chk = run({'R88': POL['R88']}, z0).set_index('case')
    gap = max(abs(chk[k]-ref[k]).max() for k in ('peak', 'iae', 'effort', 'low')); print('Archive check: largest difference =', gap)
    assert gap < 1e-6, 'This compiler does not reproduce the archived noise stream. Use GNU g++.'
    zc = cases(598130, 240); target = run({'sigmoid': POL['sigmoid']}, zc).scheduled.mean()
    def alpha(name):
        lo, hi, g = .02, .5, list(POL[name])
        for _ in range(14):
            g[2] = m = (lo+hi)/2
            if run({name: tuple(g)}, zc, .01).scheduled.mean() < target: lo = m
            else: hi = m
        return round((lo+hi)/2, 3)
    A = {n: alpha(n) for n in ('fixed', 'threshold', 'ramp', 'R88', 'R150')}
    pd.DataFrame([(n, a, target) for n, a in A.items()], columns=['policy', 'alpha', 'target_issued']).to_csv('calibration.csv', index=False)
    print('Matched alpha:', A, flush=True)
    M = dict(POL)
    for n, a in A.items():
        g = list(POL[n]); g[2] = a; M[n+'_m'] = tuple(g)
    sets = {'E': z0, 'V': cases(598131, 480), 'C': cases(598132, 480, True)}
    D = []
    for k, z in sets.items():
        for h in (.005, .01):
            d = run(M, z, h); d.insert(0, 'set', k); D.append(d)
        print('set', k, 'done', flush=True)
    D = pd.concat(D, ignore_index=True)
    D.to_csv('trials.csv.gz', index=False, float_format='%.10g', compression={'method': 'gzip', 'mtime': 0})
    f, s = [D[D.dt == h].set_index(['set', 'model', 'case']).sort_index() for h in (.005, .01)]
    assert (f.hit == s.hit).all() and (f.floor == s.floor).all() and D.excess.max() < 1e-12 and D.mismatch.max() < 1e-12
    print('step check: no classification change, max peak change', abs(f.peak-s.peak).max())
    K = ['peak', 'iae', 'effort', 'scheduled', 'Ju1', 'Ju', 'Jy1', 'Jy', 'Eg1', 'Eg', 'tr', 'r95_1', 'low']
    g = f.groupby(['set', 'model']); T = g[K].mean(); T['hit'] = g.hit.sum(); T['floor'] = g.floor.sum()
    T = T.reindex([(k, m) for k in sets for m in M]); T.to_csv('summary.csv')
    rows = []
    for k, z in sets.items():
        n = len(z); ix = np.random.default_rng(598133).integers(0, n, (10000, n))
        for o in ('local', 'sigmoid'):
            for m in M:
                if m == o: continue
                for q in K:
                    b = f.loc[(k, o), q].values; v = f.loc[(k, m), q].values - b
                    rows.append([k, m, o, q, v.mean(), *np.quantile(v[ix].mean(1), [.025, .975]), 100*v.mean()/b.mean() if b.mean() else np.nan, n])
    pd.DataFrame(rows, columns='set policy ref metric diff lo hi pct n'.split()).to_csv('paired.csv', index=False)
    print(T.loc['V', ['peak', 'iae', 'Ju', 'Jy', 'Eg', 'tr', 'hit', 'floor']].round(4).to_string())

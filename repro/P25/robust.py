"""P25: Experiment L, unequal areas and the local gain by share grid (main article, Section 4.8; Supplement S10).

Run from repro/P25 with GNU g++:
    g++ -std=c++17 -O3 -fPIC -shared plant_unequal.cpp -o plant.so && python robust.py
plant_unequal.cpp is the P24 plant with a relative rating and separate time constants for Area 2.
"""
import ctypes as c
from multiprocessing import Pool
import numpy as np, pandas as pd
lib = c.CDLL('./plant.so'); lib.sim.restype = None
COL = ('model case kp ki share local aw T delay m1 m2 db rate tev load profile dt sensor noise soc capacity avail seed eta reserve age bias guard rho tg2 tt2 '
       'peak tail iae evpeak effort peak1 freezes minSOC maxSOC projected_s at_limit_s cap_s rawE actualE endSOC scheduled requested mismatch clips excess low '
       'Ju1 Ju2 Jy1 Jy2 Eg1 Eg2 rmax1 rmax2 tr1 tr2 r95_1 r95_2 ace1 ace2 low050 low100 minhead').split()

def sim(p):
    o = (c.c_double*38)(); lib.sim((c.c_double*29)(*p), o, None); return list(o)

def cases(seed, n):
    r = np.random.default_rng(seed); q = r.choice; u = r.uniform
    return [(q([2, 3, 4]), q([.2, .5, 2]), *u(.75, 1.25, 2), q([0, .005, .01]), q([.0017, .003]), u(.08, .16), u(.004, .012)*q([-1, 1]), q(4),
             q([0, .1, .2, .3]), q([0, .002, .005]), q([.205, .5, .795]), q([30, 180]), q([.05, .25, .75, 1]), int(r.integers(1, 2**31))) for _ in range(n)]

SAME, UNEQ = (1, .08, .3), (.15, .5)
def P(share, g, B, flag, area=SAME): return (.01, .025, share, g, B, 0, 0, flag, *area)
def job(a):
    n, g, z, h = a
    return [[n, ix, *(p := (*g[:4], 0, *v[:9], h, *v[9:], .95, *g[4:])), *sim(p)] for ix, v in enumerate(z)]
def run(M, z, h=.005):
    with Pool() as pool: rows = sum(pool.map(job, [(n, g, z, h) for n, g in M.items()], chunksize=1), [])
    d = pd.DataFrame(rows, columns=COL)
    for k in ('Ju', 'Jy', 'Eg', 'tr'): d[k] = d[k+'1'] + d[k+'2']
    d['hit'] = (d.at_limit_s > 0)*1; d['floor'] = (d.low > 0)*1; return d

if __name__ == '__main__':
    ref = pd.read_csv('../P23/summary.csv').set_index(['set', 'model']).loc[('V', 'R88')]
    chk = run({'R88': P(.5, .125, .088, 1)}, cases(598131, 480))
    gap = max(abs(chk[k].mean()-ref[k]) for k in ('peak', 'iae', 'effort', 'Eg', 'Jy', 'low')); print('Archive check: largest difference =', gap)
    assert gap < 1e-9, 'This compiler does not reproduce the archived results. Use GNU g++.'
    zr = cases(598150, 480); zn = [(*v[:11], (.203, .797)[i % 2], 30, *v[13:]) for i, v in enumerate(cases(598151, 240))]
    KIND = {'local': (0, -1, 0), 'fixed': (.5, -1, 0), 'sigmoid': (.5, -1, 2), 'R88': (.5, .088, 1), 'R150': (.5, .15, 1)}
    M1 = {f'{n}|{rho}': P(a, .125, B, f, SAME if rho == 1 else (rho, *UNEQ)) for rho in (1, .5, 2) for n, (a, B, f) in KIND.items()}
    M2 = {f'g{g}|a0|local': P(0, g, -1, 0) for g in (0, .0625, .125, .25)}
    M2 |= {f'g{g}|a{a}|B{B}': P(a, g, B, 1) for g in (0, .0625, .125, .25) for a in (.15, .3, .5, .75) for B in (.088, .15)}
    D = []
    for part, st, M, z in (('areas', 'R', M1, zr), ('grid', 'R', M2, zr), ('grid', 'N', M2, zn)):
        for h in (.005, .01): d = run(M, z, h); d.insert(0, 'set', st); d.insert(0, 'part', part); D.append(d)
        print(part, st, 'done', flush=True)
    D = pd.concat(D, ignore_index=True)
    D.to_csv('trials.csv.gz', index=False, float_format='%.10g', compression={'method': 'gzip', 'mtime': 0})
    I = ['part', 'set', 'model', 'case']; f = D[D.dt == .005].set_index(I).sort_index(); s = D[D.dt == .01].set_index(I).sort_index()
    N = pd.DataFrame([[len(f), int((f.hit != s.hit).sum()), int((f.floor != s.floor).sum()), abs(f.peak-s.peak).max(), abs(f.Eg-s.Eg).max(), D.excess.max()]],
                     columns='pairs hit_changes floor_changes max_peak max_Eg max_excess'.split()); N.to_csv('numerics.csv', index=False); print(N.to_string())
    rows = []
    for (part, st, m), x in f.groupby(level=[0, 1, 2]):
        base = f'local|{m.split("|")[1]}' if part == 'areas' else f'{m.split("|")[0]}|a0|local'
        b = f.loc[(part, st, base)]; x = x.droplevel([0, 1, 2]); n = len(x); ix = np.random.default_rng(598152).integers(0, n, (10000, n))
        r = dict(part=part, set=st, model=m, n=n, hit=x.hit.sum(), floor=x.floor.sum(), added=int(((x.floor == 1) & (b.floor == 0)).sum()), removed=int(((x.floor == 0) & (b.floor == 1)).sum()),
                 hit_added=int(((x.hit == 1) & (b.hit == 0)).sum()), evpeak_mean=x.evpeak.mean(), evpeak_max=x.evpeak.max())
        for k in ('peak', 'iae', 'effort', 'Eg', 'Ju', 'Jy', 'low'):
            v = (x[k]-b[k]).values; r[k] = x[k].mean(); r['d_'+k] = v.mean(); r['lo_'+k], r['hi_'+k] = np.quantile(v[ix].mean(1), [.025, .975])
        rows.append(r)
    R = pd.DataFrame(rows); R.to_csv('summary.csv', index=False)
    print(R[['part', 'set', 'model', 'hit', 'floor', 'added', 'removed', 'hit_added', 'peak', 'd_peak', 'effort', 'Eg', 'd_Eg', 'lo_Eg', 'hi_Eg', 'd_Jy', 'lo_Jy', 'hi_Jy', 'evpeak_max']].round(4).to_string(index=False))

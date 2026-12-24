"""P24: Experiment K, policies compared at matched EV throughput (main article, Section 4.7; Supplement S9).

Run from repro/P24 with GNU g++:
    g++ -std=c++17 -O3 -fPIC -shared plant_matched.cpp -o plant.so && python matched.py
plant_matched.cpp is the P23 plant with two more headroom floors, the minimum headroom and an optional trace.
"""
import ctypes as c, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, '../P23')
lib = c.CDLL('./plant.so'); lib.sim.restype = None
COL = ('model case kp ki share local aw T delay m1 m2 db rate tev load profile dt sensor noise soc capacity avail seed eta reserve age bias guard '
       'peak tail iae evpeak effort peak1 freezes minSOC maxSOC projected_s at_limit_s cap_s rawE actualE endSOC scheduled requested mismatch clips excess low '
       'Ju1 Ju2 Jy1 Jy2 Eg1 Eg2 rmax1 rmax2 tr1 tr2 r95_1 r95_2 ace1 ace2 low050 low100 minhead').split()

def sim(p, trace=False):
    o = (c.c_double*38)(); t = (c.c_double*(7*1800))() if trace else None
    lib.sim((c.c_double*26)(*p), o, t); return np.array(t).reshape(-1, 7) if trace else list(o)

def cases(seed, n, continuous=False):
    r = np.random.default_rng(seed); q = r.choice; u = r.uniform
    return [(q([2, 3, 4]), q([.2, .5, 2]), *u(.75, 1.25, 2), q([0, .005, .01]), q([.0017, .003]), u(.08, .16), u(.004, .012)*q([-1, 1]), q(4),
             q([0, .1, .2, .3]), q([0, .002, .005]), (u(.2, .8) if continuous else q([.205, .5, .795])),
             (q([30, 60, 120, 180]) if continuous else q([30, 180])), q([.05, .25, .75, 1]), int(r.integers(1, 2**31))) for _ in range(n)]

def P(share, g, B, flag, age=0): return (.01, .025, share, g, B, age, 0, flag)
KIND = {'fixed': (-1, 0), 'sigmoid': (-1, 2), 'threshold': (-1, 3), 'ramp': (-1, 4), 'R75': (.075, 1), 'R88': (.088, 1), 'R150': (.15, 1)}

def params(g, v, h): return (*g[:4], 0, *v[:9], h, *v[9:], .95, *g[4:])
def job(a):
    n, g, z, h = a
    return [[n, ix, *(p := params(g, v, h)), *sim(p)] for ix, v in enumerate(z)]
def run(M, z, h=.005):
    with Pool() as pool: rows = sum(pool.map(job, [(n, g, z, h) for n, g in M.items()], chunksize=1), [])
    d = pd.DataFrame(rows, columns=COL)
    for k in ('Ju', 'Jy', 'Eg', 'tr'): d[k] = d[k+'1'] + d[k+'2']
    d['hit'] = (d.at_limit_s > 0)*1; d['floor'] = (d.low > 0)*1; d['floor050'] = (d.low050 > 0)*1; d['floor100'] = (d.low100 > 0)*1
    return d

if __name__ == '__main__':
    ref = pd.read_csv('../P23/summary.csv').set_index(['set', 'model']).loc[('V', 'R88')]
    chk = run({'R88': P(.5, .125, .088, 1)}, cases(598131, 480))
    gap = max(abs(chk[k].mean()-ref[k]) for k in ('peak', 'iae', 'effort', 'Eg', 'Jy', 'low')); print('Archive check: largest difference =', gap)
    assert gap < 1e-9, 'This compiler does not reproduce the archived results. Use GNU g++.'
    zc = cases(598140, 240); target = run({'s': P(.5, .125, -1, 2)}, zc).effort.mean(); A = {'sigmoid': .5}
    for n in KIND:
        if n == 'sigmoid': continue
        lo, hi = .02, .5
        for _ in range(12):
            m = (lo+hi)/2
            if run({n: P(m, .125, *KIND[n])}, zc, .01).effort.mean() < target: lo = m
            else: hi = m
        A[n] = round((lo+hi)/2, 3)
    pd.DataFrame([(n, a, target) for n, a in A.items()], columns=['policy', 'alpha', 'target_throughput']).to_csv('calibration.csv', index=False)
    print('Matched alpha:', A, flush=True)
    # exploratory grids, calibration draws only
    G = {(b, a): P(a, .125, b, 1) for b in (0, .013, .05, .075, .088, .1, .15, .2, .3) for a in (.15, .3, .5)}
    d = run(G, zc); d['B'] = d.reserve; d['alpha'] = d.share
    d.groupby(['B', 'alpha'])[['Eg', 'Jy', 'effort', 'scheduled', 'requested', 'low050', 'low', 'low100', 'minhead', 'peak', 'iae']].mean().join(
        d.groupby(['B', 'alpha'])[['hit', 'floor050', 'floor', 'floor100']].sum()).to_csv('grid.csv')
    rows = []
    for tau in (.2, .5, 2, 'T'):
        zz = [(v[0], v[0] if tau == 'T' else tau, *v[2:]) for v in zc]
        for age in (0, 1, 2):
            e = run({b: P(.5, .125, b, 1, age) for b in (.088, .15)}, zz)
            for b, f in e.groupby('reserve'):
                rows.append([tau, age, b, f.peak.mean(), f.iae.mean(), f.Eg.mean(), f.Jy.mean(), f.effort.mean(), f.low.mean(), f.floor.sum(), f.hit.sum(), f.excess.max()])
    pd.DataFrame(rows, columns='delay age B peak iae Eg Jy effort low floor hit max_excess'.split()).to_csv('latency.csv', index=False)
    print('grids done', flush=True)
    # validation
    M = {'local': P(0, .125, -1, 0)}
    M |= {n: P(.5, .125, *k) for n, k in KIND.items()}
    M |= {n+'_m': P(A[n], .125, *k) for n, k in KIND.items() if n != 'sigmoid'}
    S = {'V': cases(598141, 480), 'C': cases(598142, 480, True)}; D = []
    for k, z in S.items():
        for h, w in ((.005, z), (.01, z), (.0025, z[:120])):
            d = run(M, w, h); d.insert(0, 'set', k); D.append(d)
        print('set', k, 'done', flush=True)
    D = pd.concat(D, ignore_index=True)
    D.to_csv('trials.csv.gz', index=False, float_format='%.10g', compression={'method': 'gzip', 'mtime': 0})
    I = ['set', 'model', 'case']; f = D[D.dt == .005].set_index(I).sort_index(); rows = []
    for h in (.01, .0025):
        s = D[D.dt == h].set_index(I).sort_index(); r = f.loc[s.index]
        rows.append([h, len(s), *[int((s[k] != r[k]).sum()) for k in ('hit', 'floor050', 'floor', 'floor100')], *[abs(s[k]-r[k]).max() for k in ('peak', 'Eg', 'Jy', 'minhead')], s.excess.max()])
    N = pd.DataFrame(rows, columns='step pairs hit_changes floor050_changes floor075_changes floor100_changes max_peak max_Eg max_Jy max_minhead max_excess'.split())
    N.to_csv('numerics.csv', index=False); print(N.to_string())
    K = ['effort', 'Eg', 'Ju', 'Jy', 'tr', 'peak', 'iae', 'low050', 'low', 'low100', 'minhead', 'scheduled', 'requested', 'actualE']
    E = ['hit', 'floor050', 'floor', 'floor100']; g = f.groupby(['set', 'model'])
    T = g[K].mean().join(g[E].sum()).reindex([(k, m) for k in S for m in M]); T.to_csv('summary.csv')
    rows = []
    for k, z in S.items():
        n = len(z); ix = np.random.default_rng(598143).integers(0, n, (10000, n))
        for o in ('local', 'sigmoid'):
            for m in M:
                if m == o: continue
                for q in K + E:
                    b = f.loc[(k, o), q].values.astype(float); v = f.loc[(k, m), q].values - b
                    rows.append([k, m, o, q, v.mean(), *np.quantile(v[ix].mean(1), [.025, .975]), 100*v.mean()/b.mean() if b.mean() else np.nan, int((v < -1e-9).sum()), int((v > 1e-9).sum()), n])
    pd.DataFrame(rows, columns='set policy ref metric diff lo hi pct lower higher n'.split()).to_csv('paired.csv', index=False)
    # strata
    q = f.reset_index(); q['soc_band'] = np.where(q.set == 'V', q.soc.map('{:.3f}'.format), pd.cut(q.soc, [.2, .25, .3, .7, .75, .8], include_lowest=True).astype(str))
    q.groupby(['set', 'model', 'capacity', 'soc_band']).agg(n=('floor', 'size'), hit=('hit', 'sum'), floor=('floor', 'sum'), low=('low', 'mean'), Eg=('Eg', 'mean')).to_csv('strata.csv')
    # trace selected by the rule in PROTOCOL.md
    r, l = f.loc[('V', 'R88')].low, f.loc[('V', 'local')].low; x = r[(r > 0) & (l == 0)]; case = int((x-x.median()).abs().idxmin())
    print('trace case', case, 'from', len(x), 'exposed', S['V'][case]); W = []
    for m in ('local', 'sigmoid', 'R88', 'R150'):
        t = pd.DataFrame(sim(params(M[m], S['V'][case], .005), True), columns='f1 f2 q e y1 soc headroom'.split()); t.insert(0, 't', np.arange(1800)/10); t.insert(0, 'model', m); t.insert(0, 'case', case); W.append(t)
    pd.concat(W).to_csv('traces.csv', index=False, float_format='%.8g')
    print(T.round(4).to_string())

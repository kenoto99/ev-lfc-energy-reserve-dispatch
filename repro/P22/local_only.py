"""P22: local-only control (remote share 0) on the 240 draws of Experiment I (seed 598120).

Run from repro/P22 with P17 beside it:
    g++ -std=c++17 -O3 -fPIC -shared ../P17/plant.cpp -o plant.so && cp ../P17/run.py . && python local_only.py
Designs, solver and draws are those of P17. Telemetry variants do not affect a policy without remote orders.
Paired intervals reuse the P17 resampling indices (seed 598121, 10,000 resamples).
Outputs: local_only.csv (5 and 10 ms), local_only_summary.csv, local_only_paired.csv.
"""
from run import *
import os
P17 = os.environ.get('P17_FINE', '../P17/fine.csv')
z = cases(598120, 240)
full = [(*r[:13], 1., r[14]) for r in z]
edge = [(*r[:11], .203 if i % 2 == 0 else .797, 30, r[13], r[14]) for i, r in enumerate(z)]
# Guard: the noise stream depends on the C++ standard library. Clang on macOS gives a different stream,
# which breaks the pairing with the archived P17 results. Use GNU g++ (Linux, Colab or Homebrew gcc).
ref = pd.read_csv(P17); ref = ref[(ref.design == 'exact') & (ref.model == 'fixed')].set_index('case').peak
chk = run({'fixed': (.01, .025, .5, .125, -1, 0, 0, 0)}, z, .005, .95).set_index('case').peak
gap = abs(chk - ref).max(); print('Archive check: largest peak difference (mHz) =', gap)
assert gap < 1e-6, 'This compiler does not reproduce the archived noise stream. Use GNU g++.'
model = {'local': (.01, .025, 0, .125, 0, 0, 0, -1)}
out = []
for h in (.005, .01):
    for name, x in (('exact', z), ('full', full), ('edge', edge)):
        d = run(model, x, h, .95); d['design'] = name; out.append(d)
d = pd.concat(out, ignore_index=True); d.to_csv('local_only.csv', index=False)
d['hit'] = d.at_limit_s > 0; d['floor'] = d.low > 0
s = d.groupby(['dt', 'design'], sort=False).agg(peak=('peak', 'mean'), iae=('iae', 'mean'), effort=('effort', 'mean'),
    low=('low', 'mean'), hits=('hit', 'sum'), floor=('floor', 'sum'))
s.to_csv('local_only_summary.csv'); print(s)
a = d[d.dt == .005].set_index(['design', 'case']); b = d[d.dt == .01].set_index(['design', 'case'])
print('step check: flips', (a.hit != b.hit).sum(), (a.floor != b.floor).sum(), 'max peak change', abs(a.peak - b.peak).max())
f = pd.read_csv(P17); ix = np.random.default_rng(598121).integers(0, 240, (10000, 240)); rows = []
for des in ('exact', 'full', 'edge'):
    for m in ('R13', 'R75', 'R88', 'R150', 'sigmoid', 'fixed'):
        g = f[(f.design == des) & (f.model == m)].set_index('case')
        for k in ('peak', 'iae', 'effort', 'low'):
            v = (g[k] - a.loc[des][k]).values
            rows.append([des, m, k, v.mean(), *np.quantile(v[ix].mean(1), [.025, .975])])
        if des == 'exact':
            print(m, 'same below-floor cases as local-only:', ((g.low > 0) == a.loc[des].floor).all())
p = pd.DataFrame(rows, columns='design policy metric mean_diff lo hi'.split()); p.to_csv('local_only_paired.csv', index=False)
print(p[p.design == 'exact'].round(5).to_string(index=False)); print(p[(p.design=='edge')&(p.policy=='R88')].round(5))

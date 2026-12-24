"""Main Figure 5 and Supplement figures for Experiments J and K. Usage: python figures.py OUTPUT_FOLDER (run from repro/P24)."""
import sys
from pathlib import Path
import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O = Path(sys.argv[1]); W = 5.79
NAVY, TEAL, ORANGE, GREY = '#15364e', '#00746e', '#b64319', '#6b7580'
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'Liberation Serif', 'Times'], 'mathtext.fontset': 'stix',
    'font.size': 8.5, 'axes.labelsize': 8.5, 'axes.titlesize': 8.5, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7.5,
    'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titlelocation': 'left'})
S = pd.read_csv('summary.csv').set_index(['set', 'model'])

def tradeoff():
    f, ax = plt.subplots(1, 2, figsize=(W, 2.75), layout='constrained', sharey=True)
    pos = {'V': {'local': (7, -2, 'left'), 'fixed': (3, -11, 'center'), 'sigmoid': (4, 6, 'left'), 'threshold': (6, 3, 'left'), 'R88': (-6, -5, 'right'), 'R150': (4, 6, 'left'), 'fixed_m': (-7, -10, 'right'), 'R88_m': (-7, 1, 'right')},
           'C': {'local': (7, -2, 'left'), 'sigmoid': (4, 6, 'left'), 'threshold': (4, 6, 'left'), 'ramp': (4, 6, 'left'), 'R150': (-6, -8, 'right'), 'R150_m': (-6, -9, 'right')}}
    name = {'local': 'Local', 'fixed': 'Fixed', 'sigmoid': 'Sigmoid', 'threshold': 'Threshold, ramp', 'ramp': 'Ramp', 'R88': '0.088', 'R150': '0.150', 'fixed_m': 'Fixed', 'R88_m': '0.088', 'R150_m': '0.150'}
    for a, k, t in zip(ax, 'VC', ['(a) Three starting SOC values', '(b) Continuous starting SOC']):
        base = S.loc[(k, 'local'), 'floor']
        for m in ('local', 'fixed', 'sigmoid', 'threshold', 'ramp', 'R88', 'R150', 'fixed_m', 'R88_m', 'R150_m'):
            r = S.loc[(k, m)]; add = r.floor - base; c = ORANGE if add > 5 else TEAL
            a.plot(r.effort, r.Eg, 's' if add > 5 else 'o', ms=5, mec=c, mew=1.1, mfc='white' if m.endswith('_m') else c, ls='')
            if m in pos[k]:
                x, y, h = pos[k][m]; n = f'{name[m]}'
                if k == 'C' and m == 'threshold': n = 'Threshold'
                if k == 'C' and m == 'R150': n = 'Fixed, 0.088, 0.150'
                if k == 'C' and m == 'R150_m': n = 'Fixed, 0.088,\n0.150'
                if k == 'V' and add > 5: n += f' (+{int(add)})'
                a.annotate(n, (r.effort, r.Eg), xytext=(x, y), textcoords='offset points', ha=h, fontsize=7.5, va='top' if '\n' in n else 'baseline')
        a.set(title=t, xlabel='Mean EV throughput $E$ (pu s)', xlim=(.07, .43), ylim=(.64, 1.08))
    ax[0].set_ylabel('Generation deviation $E_g$ (pu s)')
    H = [plt.Line2D([], [], marker='o', ls='', ms=5, mec=c, mfc=c, label=l) if s else plt.Line2D([], [], marker='s', ls='', ms=5, mec=c, mfc=c, label=l) for c, s, l in ((TEAL, 1, 'At most 3 added cases'), (ORANGE, 0, 'More than 30 added cases'))]
    H.append(plt.Line2D([], [], marker='o', ls='', ms=5, mec=NAVY, mfc='white', mew=1.1, label=r'$\alpha$ matched to sigmoid'))
    ax[1].legend(handles=H, frameon=False, loc='upper right', handletextpad=.2); return f

def forest():
    p = pd.read_csv('../P23/paired.csv'); p = p[(p.ref == 'local') & (p.set == 'V')].set_index(['policy', 'metric'])
    M = [('Eg', '$E_g$ (pu s)', 1), ('Ju', '$J_u$ ($10^{-3}$ pu)', 1e3), ('Jy', '$J_y$ ($10^{-3}$ pu)', 1e3), ('effort', '$E$ (pu s)', 1),
         ('tr', 'Ramp-limit time (area s)', 1), ('peak', '$P_f$ (mHz)', 1), ('iae', '$J_a$ ($10^{-3}$ pu s)', 1e3), ('low', 'Time below floor (s)', 1)]
    P = ['fixed', 'sigmoid', 'threshold', 'ramp', 'R88', 'R150']; L = ['Fixed', 'Sigmoid', 'Threshold', 'Ramp', '0.088', '0.150']
    f, ax = plt.subplots(2, 4, figsize=(W, 3.6), layout='constrained', sharey=True)
    for a, (m, t, s) in zip(ax.flat, M):
        for i, q in enumerate(P):
            r = p.loc[(q, m)]; a.plot([r.lo*s, r.hi*s], [i, i], color=TEAL, lw=1.4); a.plot(r['diff']*s, i, 'o', ms=3.6, color=TEAL)
        a.axvline(0, color=GREY, lw=.8, ls=(0, (3, 2))); a.set_xlabel(t); a.set_yticks(range(len(P)), L); a.set_ylim(len(P)-.5, -.5); a.margins(x=.1); a.locator_params(axis='x', nbins=4)
    return f

def surface():
    g = pd.read_csv('grid.csv'); f, ax = plt.subplots(1, 3, figsize=(W, 2.2), layout='constrained', sharey=True)
    for a, k, F in zip(ax, ['floor050', 'floor', 'floor100'], [.05, .075, .1]):
        for al, c, m, ls in ((.15, NAVY, 'o', ':'), (.3, TEAL, 's', '--'), (.5, ORANGE, '^', '-')):
            d = g[g.alpha == al]; a.plot(d.B, d[k], marker=m, ms=3.4, lw=1, ls=ls, color=c, label=fr'$\alpha={al:.2f}$')
        a.axvline(F, color=GREY, lw=.8); a.set(title=f'Floor {F:.3f} pu s', xlabel='Reserve $B$ (pu s)', ylim=(-1, 38), xlim=(-.01, .31))
    ax[0].set_ylabel('Cases below floor (of 240)'); ax[0].legend(frameon=False, loc='upper right'); return f

def traces():
    d = pd.read_csv('traces.csv'); d['y1'] *= 1000; d['q'] *= 1000; d['e'] *= 1000
    f, ax = plt.subplots(3, 2, figsize=(W, 4.7), layout='constrained', sharex=True)
    for a, (k, t) in zip(ax.flat, [('f1', 'Area 1 frequency (mHz)'), ('q', 'Remote order ($10^{-3}$ pu)'), ('e', 'Fleet power ($10^{-3}$ pu)'), ('y1', 'Area 1 turbine ($10^{-3}$ pu)'), ('soc', 'SOC'), ('headroom', 'Smaller headroom (pu s)')]):
        for m, c, ls, l in (('local', GREY, '-', 'Local'), ('sigmoid', NAVY, ':', 'Sigmoid'), ('R88', ORANGE, '-', '0.088'), ('R150', TEAL, '--', '0.150')):
            z = d[d.model == m]; a.plot(z.t, z[k], color=c, ls=ls, lw=1, label=l)
        a.set_ylabel(t); a.set_xlim(0, 180)
    ax[2, 1].axhline(.075, color='k', lw=.7); ax[2, 1].text(178, .077, 'floor', ha='right', va='bottom', fontsize=7.5)
    for a in ax[2]: a.set_xlabel('Time (s)')
    f.legend(*ax[0, 0].get_legend_handles_labels(), loc='outside upper center', ncols=4, frameon=False); return f

if __name__ == '__main__':
    for n, g in dict(tradeoff=tradeoff, forest=forest, surface=surface, traces=traces).items():
        f = g(); f.savefig(O/f'{n}.pdf'); f.savefig(f'/tmp/{n}.png', dpi=170) if len(sys.argv) > 2 else None; plt.close(f)

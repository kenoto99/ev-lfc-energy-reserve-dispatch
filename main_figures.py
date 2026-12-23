"""Figures 1 to 3 of the main article in one serif typeface at final printed width (147 mm).

Usage: python main_figures.py PATH_TO_ARCHIVE OUTPUT_FOLDER
Reads repro/P16/confirm_stats.csv and repro/P17/ablation_summary.csv from the archive.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
R, O = Path(sys.argv[1]), Path(sys.argv[2])
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'Liberation Serif', 'Times'],
    'mathtext.fontset': 'stix', 'font.size': 8.5, 'axes.labelsize': 8.5, 'axes.titlesize': 8.5, 'xtick.labelsize': 7.5,
    'ytick.labelsize': 7.5, 'legend.fontsize': 7.5, 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False})
W = 5.79
NAVY, TEAL, ORANGE = '#15364e', '#00746e', '#b64319'

def fig1():
    f, a = plt.subplots(figsize=(W, 2.75)); a.set(xlim=(-.5, 100.5), ylim=(-3, 46)); a.axis('off')
    def box(x, y, w, h, s, c=NAVY, lw=.9):
        a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=.8', lw=lw, ec=c, fc=c + '0d'))
        a.text(x + w/2, y + h/2, s, ha='center', va='center', color=c, fontsize=8, linespacing=1.25)
    def path(pts, c=NAVY, ls='-'):
        x, y = zip(*pts[:-1]); a.plot(x, y, color=c, lw=1, ls=ls)
        a.annotate('', pts[-1], pts[-2], arrowprops=dict(arrowstyle='-|>', color=c, shrinkA=0, shrinkB=0, lw=1, ls=ls, mutation_scale=8))
    box(0, 20, 13, 9, 'Area 1 PI\n2–4 s')
    box(20, 17, 21, 15, 'Reserve supervisor\n$q=\\mathrm{clip}_{\\beta}(\\alpha c_1)$\n$u_1=c_1-q$', ORANGE, 1.3)
    box(48, 37, 18, 8, 'Governor and\nturbine')
    box(48, 20.5, 13, 8, 'Delay\nand hold', ORANGE)
    box(48, 5, 13, 8, 'Local droop\n100 ms', TEAL)
    box(68, 18.5, 14, 12, 'EV fleet: lag,\npower and\nSOC limits', TEAL)
    box(88, 20, 12, 9, 'Two areas\nand tie line')
    path([(13, 24.5), (20, 24.5)]); a.text(16.3, 25.6, '$c_1$', ha='center', color=NAVY)
    path([(25, 32), (25, 41), (48, 41)]); a.text(36, 42, '$u_1$', ha='center', color=NAVY)
    path([(66, 41), (94, 41), (94, 29)])
    path([(41, 24.5), (48, 24.5)], ORANGE); a.text(44.3, 25.6, '$q$', ha='center', color=ORANGE)
    path([(61, 24.5), (68, 24.5)], ORANGE)
    path([(61, 9), (64.5, 9), (64.5, 21), (68, 21)], TEAL); a.text(65.2, 12, '$\\ell$', color=TEAL)
    path([(82, 24.5), (88, 24.5)], TEAL); a.text(85, 25.6, '$e$', ha='center', color=TEAL)
    path([(75, 30.5), (75, 35), (36, 35), (36, 32)], TEAL, (0, (3, 1.5)))
    a.text(55.5, 31.4, 'SOC report (age, error bound)', ha='center', color=TEAL, fontsize=8)
    path([(94, 20), (94, 0), (6.5, 0), (6.5, 20)]); path([(44, 0), (44, 9), (48, 9)], TEAL)
    a.text(42.8, 5, '$f_1$', ha='right', color=TEAL); a.text(78, 1, 'Frequency and tie flow for ACE', ha='center', color=NAVY, fontsize=8)
    f.subplots_adjust(0, 0, 1, 1); return f

def fig2():
    t = pd.read_csv(R/'repro/P16/confirm_stats.csv', dtype={'policy': str}).set_index('policy')
    f, ax = plt.subplots(1, 2, figsize=(W, 2.35), layout='constrained')
    for x, col, lab in zip(ax, ['hits', 'low'], ['Cases reaching an SOC limit', 'Mean time below floor (s)']):
        for st, c, m in [(False, '#8a949e', 's'), (True, TEAL, 'o')]:
            z = t[t['front_' + col] == st].drop(index='sigmoid', errors='ignore')
            x.plot(z.IAE, z[col], 'o-' if st else 's', ms=4 if st else 3.4, color=c, lw=1, label='Nondominated' if st else 'Dominated')
        for i, tag, off in [('fixed', 'Fixed', (6, -3) if col == 'hits' else (0, 6)), ('0.013', '0.013', (3, 8) if col == 'hits' else (-3, -13)), ('0.088', '0.088', (3, 7))]:
            r = t.loc[i]; x.annotate(tag, (r.IAE, r[col]), xytext=off, textcoords='offset points', fontsize=7.5)
        x.set(xlabel='Mean tracking IAE (pu s)', ylabel=lab); x.margins(.08, .12); x.set_xticks([.13, .14, .15, .16])
    ax[0].legend(frameon=False, loc='upper right'); return f

def fig3():
    s = pd.read_csv(R/'repro/P17/ablation_summary.csv').set_index(['design', 'model']); M = ['R13', 'R75', 'R88', 'R150']
    f, ax = plt.subplots(1, 3, figsize=(W, 2.3), layout='constrained')
    for x, k, title, lim in zip(ax, ['peak', 'hits', 'floor'], ['Mean peak (mHz)', 'SOC limit encounters', 'Below-floor cases'], [(27, 50), (-1, 16), (-3, 50)]):
        for n, c, dy, lab, m in [('exact', TEAL, -.15, 'Droop on', 'o'), ('off', ORANGE, .15, 'Droop off', 's')]:
            v = s.loc[n].loc[M, k].values; y = np.arange(4) + dy
            x.scatter(v, y, c=c, s=16, marker=m, label=lab)
            for a, b in zip(v, y): x.annotate(format(a, '.2f' if k == 'peak' else '.0f'), (a, b), xytext=(5, 0), textcoords='offset points', fontsize=7.5, va='center')
        x.set_yticks(range(4), ['0.013', '0.075', '0.088', '0.150'] if x is ax[0] else []); x.set(ylim=(3.5, -.5), xlim=lim)
        x.set_title(title, loc='left'); x.grid(axis='x', alpha=.2)
    ax[0].set_ylabel('Reserve (pu s)'); f.legend(*ax[0].get_legend_handles_labels(), ncol=2, loc='outside lower center', frameon=False); return f

for n, g in [('system', fig1), ('front', fig2), ('loop', fig3)]:
    g().savefig(O/f'{n}.pdf')

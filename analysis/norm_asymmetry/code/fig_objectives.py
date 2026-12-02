"""Figure R2: which allocation of a fixed total depth is best depends on the objective - diagnosticity alone,
self-consistent separation, separation without a reputation fold, and long-run cooperation."""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
import figstyle as S
DATA = os.path.join(HERE, '..', 'data'); FIG = os.path.join(HERE, '..', 'figures')

OBJ = [('diag_only', 'separation, assessments of the identical environment', '#a6a6a6', 'v', (0, (3, 1.5)), -0.18),
       ('sep_mf', 'separation, self-consistent', '#257de0', 'o', '-', -0.06),
       ('sep_fold_free', 'separation, architectures without an edge fold', '#e24d8b', 'D', '-', 0.06),
       ('coop', 'mean cooperation (Fig. 4)', '#191919', 's', '-', 0.18)]


def main():
    S.setup()
    d = pd.read_csv(os.path.join(DATA, 'a3_objectives_4norms.csv'))
    best = []
    for n in L.NORM_ORDER:
        for K in range(1, 9):
            x = d[(d.norm == n) & (d.K == K)]
            b = dict(norm=n, K=K)
            for o in ('diag_only', 'sep_mf', 'coop'):
                b[o] = int(x.loc[x[o].idxmax(), 'k1'])
            y = x[~x.edge_fold & (x.sep_mf > 0.05)]
            b['sep_fold_free'] = int(y.loc[y.sep_mf.idxmax(), 'k1']) if len(y) else np.nan
            best.append(b)
    best = pd.DataFrame(best)
    best.to_csv(os.path.join(DATA, 'a3_best_allocations_by_objective.csv'), index=False)
    KF = 6
    fig = plt.figure(figsize=(S.WIDTH, 4.9))
    gs = fig.add_gridspec(3, 4, hspace=0.68, wspace=0.32, left=0.075, right=0.985, top=0.9, bottom=0.08)
    for j, n in enumerate(L.NORM_ORDER):
        x = d[(d.norm == n) & (d.K == KF)].sort_values('k1')
        # a: separation profiles at K = 6
        ax = fig.add_subplot(gs[0, j])
        ax.plot(x.k1, x.diag_only, color='#a6a6a6', ls=(0, (3, 1.5)), marker='v', ms=3)
        ax.plot(x.k1, x.sep_mf, color='#257de0', marker='o', ms=3)
        ax.plot(x.k1, x.sep_sim, ls='none', marker='o', ms=5.5, mfc='none', mec=S.INK, mew=0.6)
        ax.set_ylim(-0.4, 1.05); ax.set_xticks(range(0, KF + 1))
        ax.set_xticklabels([f'({k},{KF - k})' for k in range(KF + 1)], fontsize=5, rotation=90)
        ax.axhline(0, color=S.AXIS, lw=0.5)
        ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
        ax.set_title(S.NORM_NAME[n], fontsize=7, fontweight='bold', pad=4)
        if j == 0:
            ax.set_ylabel(f'Separation $\\Delta r$ ($K={KF}$)'); S.panel_label(ax, 'a', x=-0.36)
        # b: cooperation profile at K = 6, open markers = all-good edge branch with a fold
        ax = fig.add_subplot(gs[1, j])
        ax.plot(x.k1, x.coop, color=S.INK, lw=0.9, zorder=1)
        ff = x[~x.edge_fold]; fo = x[x.edge_fold]
        ax.scatter(ff.k1, ff.coop, s=14, color=S.INK, zorder=2, marker='s')
        ax.scatter(fo.k1, fo.coop, s=14, facecolors='white', edgecolors=S.INK, linewidths=0.7, zorder=2, marker='s')
        ax.set_ylim(0, 1.0); ax.set_xticks(range(0, KF + 1))
        ax.set_xticklabels([f'({k},{KF - k})' for k in range(KF + 1)], fontsize=5, rotation=90)
        ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
        if j == 0:
            ax.set_ylabel(f'Mean cooperation $\\bar\\rho$ ($K={KF}$)'); S.panel_label(ax, 'b', x=-0.36)
        # c: optimal tolerance depth versus total depth
        ax = fig.add_subplot(gs[2, j])
        bb = best[best.norm == n]
        ax.plot([0.6, 8.4], [0.3, 4.2], color=S.AXIS, lw=0.5, ls=':', zorder=0)
        for key, lab, col, mk, ls, off in OBJ:
            ax.plot(bb.K + off, bb[key], color=col, marker=mk, ms=3.2, ls=ls, lw=0.8,
                    mfc=col if key != 'sep_fold_free' else 'white', mec=col, mew=0.7)
        ax.set_xlim(0.5, 8.5); ax.set_ylim(-0.4, 8.4); ax.set_xticks(range(1, 9)); ax.set_yticks(range(0, 9, 2))
        ax.set_xlabel('Total depth $K$')
        ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
        ax.text(8.3, 4.35, 'balanced', fontsize=5, color=S.INK2, ha='right', rotation=22)
        if j == 0:
            ax.set_ylabel('Optimal tolerance depth $k_1^*$'); S.panel_label(ax, 'c', x=-0.36)
    h1 = [Line2D([], [], color='#a6a6a6', ls=(0, (3, 1.5)), marker='v', ms=3, label='assessments of the identical environment'),
          Line2D([], [], color='#257de0', marker='o', ms=3, label='self-consistent (mean field)'),
          Line2D([], [], ls='none', marker='o', ms=5, mfc='none', mec=S.INK, label='finite population (ED Fig. 1)')]
    fig.legend(handles=h1, loc='upper center', bbox_to_anchor=(0.53, 0.995), ncol=3, fontsize=6)
    h2 = [Line2D([], [], ls='none', marker='s', ms=3.5, color=S.INK, label='all-good ALLD–DISC edge branch continuous'),
          Line2D([], [], ls='none', marker='s', ms=3.5, mfc='white', mec=S.INK, label='edge branch ends at a fold')]
    fig.legend(handles=h2, loc='upper center', bbox_to_anchor=(0.53, 0.648), ncol=2, fontsize=6)
    h3 = [Line2D([], [], color=c, marker=m, ms=3.2, ls=ls, lw=0.8, mfc=c if k != 'sep_fold_free' else 'white', mec=c, label=lab)
          for k, lab, c, m, ls, off in OBJ]
    fig.legend(handles=h3, loc='lower center', bbox_to_anchor=(0.53, -0.045), ncol=4, fontsize=5.8)
    S.save(fig, os.path.join(FIG, 'R2_objectives_and_optimal_allocation'))
    print(best.to_string())


if __name__ == '__main__':
    main()

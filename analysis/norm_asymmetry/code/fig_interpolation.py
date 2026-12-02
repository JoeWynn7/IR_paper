"""Figure R4: from Stern Judging (p = 0) to Simple Standing (p = 1) at q = 1 - norm descriptors and the
allocation of a fixed total depth preferred by different objectives."""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
import figstyle as S
DATA = os.path.join(HERE, '..', 'data'); FIG = os.path.join(HERE, '..', 'figures')

LINES = [('diag_only', 'separation, assessments of the identical environment', '#a6a6a6', 'v', (0, (3, 1.5))),
         ('sep_mf', 'separation, self-consistent', '#257de0', 'o', '-'),
         ('coop', 'mean cooperation', '#191919', 's', '-')]


def heat(ax, best, obj, title, ibs=None):
    ps = np.sort(best.p.unique()); Ks = np.arange(1, 9)
    M = np.full((len(Ks), len(ps)), np.nan); T = np.full_like(M, np.nan)
    for i, K in enumerate(Ks):
        for j, p in enumerate(ps):
            r = best[(best.K == K) & np.isclose(best.p, p)]
            if len(r):
                M[i, j] = r[f'{obj}_k1'].iloc[0] / K; T[i, j] = r[f'{obj}_k1'].iloc[0]
    dp = ps[1] - ps[0]
    im = ax.imshow(M, origin='lower', aspect='auto', cmap=S.ALLOC_CMAP, vmin=0, vmax=1,
                   extent=(ps[0] - dp / 2, ps[-1] + dp / 2, 0.5, 8.5), interpolation='nearest')
    for i, K in enumerate(Ks):
        for j, p in enumerate(ps):
            if j % 2 == 0 and np.isfinite(T[i, j]):
                ax.text(p, K, int(T[i, j]), ha='center', va='center', fontsize=4.2,
                        color='white' if abs(M[i, j] - 0.5) > 0.3 else S.INK)
    if ibs is not None:
        for (p, K), k1 in ibs.items():
            ax.scatter([p], [K], s=26, facecolors='none', edgecolors=S.INK if k1 == best[(best.K == K) & np.isclose(best.p, p)][f'{obj}_k1'].iloc[0] else '#ec4647', linewidths=0.8)
    ax.set_xlabel('$p$  (SJ $\\rightarrow$ SS, $q=1$)'); ax.set_yticks(range(1, 9))
    ax.set_title(title, fontsize=6.5, pad=3)
    return im


def main():
    S.setup()
    best = pd.read_csv(os.path.join(DATA, 'a5_interp_best.csv'))
    a1 = pd.read_csv(os.path.join(DATA, 'a1_fixed_environments.csv'))
    mf = pd.read_csv(os.path.join(DATA, 'scan_interp.csv')).drop_duplicates(['p', 'q', 'k1', 'k2'], keep='last')
    ibs_best = None
    f_ibs = os.path.join(DATA, 'ibs_interp.csv')
    if os.path.exists(f_ibs):
        ib = pd.read_csv(f_ibs).groupby(['p', 'K', 'k1', 'k2']).Dg.mean().reset_index()
        ibs_best = {(r.p, r.K): int(ib[(ib.p == r.p) & (ib.K == r.K)].sort_values('Dg').iloc[-1].k1)
                    for r in ib.drop_duplicates(['p', 'K']).itertuples() if 0 < r.p < 1}
    fig = plt.figure(figsize=(S.WIDTH, 4.3))
    gs = fig.add_gridspec(2, 4, height_ratios=[1, 1.25], hspace=0.62, wspace=0.42,
                          left=0.065, right=0.985, top=0.885, bottom=0.17)
    # a: diagnostic value in the identical environment
    ax = fig.add_subplot(gs[0, 0])
    s = a1[(a1.environment == 'ideal') & (a1.norm == 'interp_q1') & (a1.strategy == 'summary')].sort_values('p')
    ax.plot(s.p, s.Dp_coop, color=S.POS, lw=1.2); ax.plot(s.p, s.Dm_coop, color=S.NEG, lw=1.2)
    ax.text(0.97, s.Dp_coop.iloc[-1] - 0.35, 'positive', color=S.POS, ha='right', fontsize=6)
    ax.text(0.97, s.Dm_coop.iloc[-1] - 0.45, 'negative', color=S.NEG, ha='right', fontsize=6)
    ax.set_xlabel('$p$'); ax.set_ylabel('ln likelihood ratio'); ax.set_ylim(0, 3.4)
    ax.set_title('Diagnostic value (identical env.)', fontsize=6.5, pad=3)
    ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
    S.panel_label(ax, 'a', x=-0.38)
    # b: floor of the resident assessment probability and cooperator feedback slope
    ax = fig.add_subplot(gs[0, 1])
    b1 = best[best.K == 1].sort_values('p')
    ax.plot(b1.p, b1.u_floor, color=S.INK, lw=1.2)
    ax.set_xlabel('$p$'); ax.set_ylabel('$u_{\\min}$'); ax.set_ylim(0.45, 0.8)
    ax.set_title('Floor of DISC assessments', fontsize=6.5, pad=3)
    ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
    S.panel_label(ax, 'b', x=-0.38)
    # c: number of architectures (K <= 8) with a fold of the all-good edge branch / bistable resident
    ax = fig.add_subplot(gs[0, 2])
    g = mf[mf.K >= 1].groupby('p').agg(fold=('edge_jump', 'sum'), bist=('bistable', 'sum')).reset_index()
    ax.plot(g.p, g.fold, color=S.INK, lw=1.2, marker='o', ms=2.5)
    ax.plot(g.p, g.bist, color=S.INK2, lw=1.0, ls=(0, (3, 1.5)))
    ax.text(0.30, 7.4, 'edge fold', fontsize=6, color=S.INK)
    ax.text(0.62, 4.6, 'bistable\nresident', fontsize=6, color=S.INK2)
    ax.set_xlabel('$p$'); ax.set_ylabel('Architectures ($K\\leq8$)')
    ax.set_title('Reputation traps', fontsize=6.5, pad=3)
    ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
    S.panel_label(ax, 'c', x=-0.38)
    # d: mean optimal tolerance share over K = 1..8
    ax = fig.add_subplot(gs[0, 3])
    for key, lab, col, mk, ls in LINES:
        m = best.groupby('p')[f'{key}_share'].mean()
        ax.plot(m.index, m.values, color=col, ls=ls, lw=1.1, marker=mk, ms=2.4)
    ax.axhline(0.5, color=S.AXIS, lw=0.6)
    ax.set_xlabel('$p$'); ax.set_ylabel('Mean optimal share $k_1^*/K$'); ax.set_ylim(0.1, 0.8)
    ax.set_title('Direction of asymmetry', fontsize=6.5, pad=3)
    ax.text(0.02, 0.775, 'tolerance-dominated', fontsize=5.2, color=S.INK2, ha='left', va='top')
    ax.text(0.02, 0.115, 'strictness-dominated', fontsize=5.2, color=S.INK2, ha='left', va='bottom')
    ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
    S.panel_label(ax, 'd', x=-0.38)
    # e-g: heat maps of the optimal allocation
    for j, (obj, title) in enumerate((('diag_only', 'Separation, identical environment'),
                                      ('sep_mf', 'Separation, self-consistent'),
                                      ('coop', 'Mean cooperation'),
                                      ('edge', 'ALLD–DISC edge threshold'))):
        ax = fig.add_subplot(gs[1, j])
        im = heat(ax, best, obj, title, ibs=ibs_best if obj == 'sep_mf' else None)
        if j == 0:
            ax.set_ylabel('Total depth $K$'); S.panel_label(ax, 'efgh'[j], x=-0.38)
        else:
            S.panel_label(ax, 'efgh'[j], x=-0.2)
    cax = fig.add_axes([0.36, 0.035, 0.28, 0.013])
    cb = fig.colorbar(im, cax=cax, orientation='horizontal')
    cb.set_ticks([0, 0.5, 1]); cb.set_ticklabels(['strictness only', 'balanced', 'tolerance only'])
    cb.ax.tick_params(labelsize=5.5, length=1.5); cb.outline.set_linewidth(0.4)
    cax.set_title('Optimal share of states on the warning path, $k_1^*/K$ (numbers: $k_1^*$)', fontsize=5.8, pad=2)
    h = [Line2D([], [], color=c, ls=ls, marker=m, ms=2.4, lw=1.1, label=lab) for k, lab, c, m, ls in LINES]
    fig.legend(handles=h, loc='upper center', bbox_to_anchor=(0.53, 1.005), ncol=3, fontsize=5.8)
    S.save(fig, os.path.join(FIG, 'R4_SJ_to_SS_interpolation'))
    print('saved R4')


if __name__ == '__main__':
    main()

"""Supplementary figure (Q3): allocation of a fixed total depth under stepwise updating, compared with direct reset.

a-d  mean realized cooperation versus total depth K for every allocation under stepwise updating (colour: allocation
     fraction k1/K, colour map of Fig. 4); dark line: best allocation at each K under stepwise updating, labelled;
     vermilion dashed line: best allocation under direct reset (main model, Fig. 4), labelled where it differs.
e-h  mean cooperation over the depth plane k1, k2 <= 7 under stepwise updating; dots mark allocations at which pure DISC
     resists rare ALLD and ALLC (identical set under both rules); open star: plane maximum.
i-l  difference stepwise minus direct reset over the same plane.
Input: ../data/q3/depth_results.csv, best_allocations.csv. Output: ../figures/SFig_q3_allocation.{pdf,svg,png}
"""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import style as S

Q3 = os.path.join(HERE, '..', 'data', 'q3')
FIG = os.path.join(HERE, '..', 'figures')
NORMS = ['SC', 'SH', 'SJ', 'SS']
CMAP = LinearSegmentedColormap.from_list('allocation', ['#C9853D', '#E6E6E6', '#0A5A86'])
CNORM = Normalize(0, 1)
PLANE = LinearSegmentedColormap.from_list('plane', ['#FFFFFF', '#C9DCEB', '#6E9FC6', '#2B6597', '#0B3C66'])
DIFF = LinearSegmentedColormap.from_list('diff', [S.C_RESET_DARK, S.C_RESET, '#F6D8CF', '#FFFFFF', '#CDEDE3', S.C_STEP, S.C_STEP_DARK])


def spread_x(K, group, best_k1):
    x = np.full(len(group), float(K)); k1 = group.k1.to_numpy(int)
    left, right = np.flatnonzero(k1 < best_k1), np.flatnonzero(k1 > best_k1)
    if len(left): x[left] += np.linspace(-.12, -.12 / len(left), len(left))
    if len(right): x[right] += np.linspace(.12 / len(right), .12, len(right))
    return x


def total_depth(ax, d, best, norm):
    part = d[(d.rule == 'stepwise') & (d.norm == norm) & (d.K <= 8)]
    bs = best[(best.rule == 'stepwise') & (best.norm == norm)].sort_values('K')
    br = best[(best.rule == 'reset') & (best.norm == norm)].sort_values('K')
    for K, g in part.groupby('K'):
        b = bs[bs.K == K].iloc[0]
        ax.vlines(K, g.mean_cooperation.min(), g.mean_cooperation.max(), color='#D9E0E3', lw=.6, linestyles=(0, (2, 2)), zorder=1)
        ax.scatter(spread_x(K, g, int(b.k1)), g.mean_cooperation, c=g.allocation_fraction, cmap=CMAP, norm=CNORM, s=9,
                   edgecolors='none', zorder=2)
    ax.plot(br.K, br.mean_cooperation, color=S.C_RESET, lw=0.9, ls=(0, (3, 1.5)), zorder=3)
    ax.scatter(br.K, br.mean_cooperation, s=14, facecolors='white', edgecolors=S.C_RESET, linewidths=0.6, zorder=4)
    ax.plot(bs.K, bs.mean_cooperation, color='#34383A', lw=1.0, zorder=5)
    ax.scatter(bs.K, bs.mean_cooperation, c=bs.allocation_fraction, cmap=CMAP, norm=CNORM, s=18, edgecolors='#34383A',
               linewidths=0.35, zorder=6)
    for rs, rr in zip(bs.itertuples(), br.itertuples()):
        if rs.K == 0:
            continue
        col = tuple(np.asarray(CMAP(rs.allocation_fraction)[:3]) * .7)
        ax.annotate(f'({rs.k1},{rs.k2})', (rs.K, rs.mean_cooperation), xytext=(0, 5), textcoords='offset points',
                    ha='center', va='bottom', fontsize=S.FS_SMALL - 1, color=col, rotation=90)
        if (rs.k1, rs.k2) != (rr.k1, rr.k2):
            ax.annotate(f'({rr.k1},{rr.k2})', (rr.K, rr.mean_cooperation), xytext=(0, -5), textcoords='offset points',
                        ha='center', va='top', fontsize=S.FS_SMALL - 1, color=S.C_RESET, rotation=90)
    ax.set(xlim=(-.5, 8.5), ylim=(-.03, 1.12), xticks=range(9), yticks=[0, .5, 1])
    ax.set_title(S.NORM_NAMES[norm], pad=3)


def plane(ax, d, norm, field):
    g = d[(d.norm == norm) & (d.k1 <= 7) & (d.k2 <= 7)]
    st = g[g.rule == 'stepwise'].set_index(['k2', 'k1']).sort_index()
    rs = g[g.rule == 'reset'].set_index(['k2', 'k1']).sort_index()
    if field == 'stepwise':
        Z = st.mean_cooperation.unstack().to_numpy()
        im = ax.pcolormesh(np.arange(9) - .5, np.arange(9) - .5, Z, cmap=PLANE, norm=Normalize(0, 1), shading='flat',
                           edgecolors='white', linewidth=0.25)
        prot = st.disc_locally_protected.unstack().to_numpy()
        yy, xx = np.nonzero(prot)
        ax.scatter(xx, yy, s=1.3, c='#222222', linewidths=0, zorder=3)
        j = np.unravel_index(np.nanargmax(Z), Z.shape)
        ax.scatter(j[1], j[0], marker='*', s=38, facecolors='none', edgecolors='#FFD34E', linewidths=0.8, zorder=4)
    else:
        Z = (st.mean_cooperation - rs.mean_cooperation).unstack().to_numpy()
        im = ax.pcolormesh(np.arange(9) - .5, np.arange(9) - .5, Z, cmap=DIFF, norm=TwoSlopeNorm(0, -0.125, 0.125),
                           shading='flat', edgecolors='white', linewidth=0.25)
        for rule, mk in (('reset', 's'), ('stepwise', 'o')):
            q = (st if rule == 'stepwise' else rs).mean_cooperation.unstack().to_numpy()
            j = np.unravel_index(np.nanargmax(q), q.shape)
            ax.scatter(j[1], j[0], marker=mk, s=16, facecolors='none', edgecolors=S.RULE_COLOR[rule], linewidths=0.9, zorder=4)
    ax.set(xlim=(-.5, 7.5), ylim=(-.5, 7.5), xticks=range(0, 8), yticks=range(0, 8), aspect='equal')
    ax.tick_params(length=1.5, pad=1)
    return im


if __name__ == '__main__':
    S.apply()
    d = pd.read_csv(os.path.join(Q3, 'depth_results.csv'))
    best = pd.read_csv(os.path.join(Q3, 'best_allocations.csv'))
    fig = plt.figure(figsize=(S.FIG_WIDTH, 6.6))
    W, H = S.FIG_WIDTH, 6.6
    L, CW, GAP = 0.48, 1.42, 0.22
    axes_a = []
    for i, norm in enumerate(NORMS):
        ax = S.add_axes_in(fig, L + i * (CW + GAP), 4.55, CW, 1.80)
        total_depth(ax, d, best, norm)
        ax.set_xlabel(r'Total depth $K=k_1+k_2$')
        if i == 0:
            ax.set_ylabel(r'Mean cooperation $\bar\rho$')
        else:
            ax.set_yticklabels([])
        S.panel_letter(ax, 'abcd'[i], dx=14 if i else 22)
        axes_a.append(ax)
    cax = S.add_axes_in(fig, L + 4 * (CW + GAP) - 0.05, 4.75, 0.07, 1.40)
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=CNORM, cmap=CMAP), cax=cax, ticks=[0, .5, 1])
    cb.ax.set_yticklabels(['0', '0.5', '1'])
    cb.set_label(r'Allocation $k_1/K$', labelpad=2)
    cb.outline.set_linewidth(.4)
    fig.legend(handles=[Line2D([], [], ls='none', marker='o', color='#7095A8', ms=3, label='All allocations (stepwise)'),
                        Line2D([], [], color='#34383A', marker='o', mfc='#7095A8', ms=4, lw=1.0, label='Best at each $K$, stepwise'),
                        Line2D([], [], color=S.C_RESET, marker='o', mfc='white', ms=3.5, lw=0.9, ls=(0, (3, 1.5)),
                               label='Best at each $K$, direct reset (Fig. 4)')],
               loc='center', ncol=3, bbox_to_anchor=((L + 3.3) / W, 4.02 / H), columnspacing=1.6, handlelength=2.0)
    for row, (field, y0, lab) in enumerate((('stepwise', 2.12, 'efgh'), ('diff', 0.12, 'ijkl'))):
        for i, norm in enumerate(NORMS):
            ax = S.add_axes_in(fig, L + i * (CW + GAP) + 0.12, y0, 1.30, 1.30)
            im = plane(ax, d, norm, field)
            ax.set_xlabel(r'Tolerance depth $k_1$', labelpad=1)
            if i == 0:
                ax.set_ylabel(r'Strictness depth $k_2$', labelpad=1)
            else:
                ax.set_yticklabels([])
            if row == 0:
                ax.set_title(S.NORM_NAMES[norm], pad=3)
            S.panel_letter(ax, lab[i], dx=14 if i else 22)
        cax = S.add_axes_in(fig, L + 4 * (CW + GAP) - 0.05, y0 + 0.12, 0.07, 1.06)
        cb = fig.colorbar(im, cax=cax, ticks=[0, .5, 1] if field == 'stepwise' else [-0.12, 0, 0.12])
        cb.set_label(r'$\bar\rho$, stepwise' if field == 'stepwise' else r'$\Delta\bar\rho$ (stepwise $-$ reset)', labelpad=2)
        cb.outline.set_linewidth(.4)
    fig.text((L + 3.3) / W, 1.76 / H, 'Dots: pure DISC resists rare ALLD and ALLC (same allocations under both rules);  '
             'star: plane maximum;  square / circle: plane maximum under direct reset / stepwise', ha='center',
             va='center', fontsize=S.FS_SMALL)
    S.save(fig, FIG, 'SFig_q3_allocation')
    print('saved SFig_q3_allocation')

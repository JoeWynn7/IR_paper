"""Figure R3: direct effects of tolerance and strictness depth on a fixed stream of assessments versus
their self-consistent effects, for each strategy, and the attribution of the gain in separation."""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
import figstyle as S
import a2_direct_feedback as A2
DATA = os.path.join(HERE, '..', 'data'); FIG = os.path.join(HERE, '..', 'figures')


def attribution(p, q, base, new):
    rb, rn, ub, un, d, t = A2.change(p, q, base, new)
    return dict(coop_direct=0.5 * (d[0] + d[2]), coop_total=0.5 * (t[0] + t[2]),
                def_direct=-d[1], def_total=-t[1])


def main():
    S.setup()
    sw = pd.read_csv(os.path.join(DATA, 'a2_sweeps.csv'))
    fig = plt.figure(figsize=(S.WIDTH, 5.0))
    gs = fig.add_gridspec(3, 4, height_ratios=[1, 1, 0.9], hspace=0.62, wspace=0.32,
                          left=0.075, right=0.975, top=0.92, bottom=0.07)
    rows_att = []
    for j, n in enumerate(L.NORM_ORDER):
        p, q = L.NORMS[n]
        for i, (path, xlabel, ref) in enumerate((('tolerance', 'Tolerance depth $k_1$ ($k_2=0$)', '(0,0)'),
                                                 ('strictness_k1_1', 'Strictness depth $k_2$ ($k_1=1$)', '(1,0)'))):
            ax = fig.add_subplot(gs[i, j])
            d = sw[(sw.norm == n) & (sw.path == path)]
            for s in ('ALLC', 'DISC', 'ALLD'):
                x = d[d.strategy == s].sort_values('depth')
                ax.plot(x.depth, x.total, color=S.STRAT[s], lw=1.2, marker='o', ms=2.6, mec='white', mew=0.3)
                ax.plot(x.depth, x.direct, color=S.STRAT[s], lw=0.9, ls=(0, (2.5, 1.5)))
            ax.set_ylim(-0.03, 1.03); ax.set_xlim(-0.3, 8.3); ax.set_xticks(range(0, 9, 2))
            ax.set_xlabel(xlabel)
            ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
            if i == 0:
                ax.set_title(S.NORM_NAME[n], fontsize=7, fontweight='bold', pad=4)
            if j == 0:
                ax.set_ylabel('Reputation $r_I$')
                S.panel_label(ax, 'ab'[i], x=-0.36)
            # mark the selected architecture where it lies on the path
            k1s, k2s = L.SELECTED[n]
            on = (path == 'tolerance' and k2s == 0) or (path == 'strictness_k1_1' and k1s == 1)
            if on:
                ax.axvline(k1s if path == 'tolerance' else k2s, color=S.AXIS, lw=0.6, zorder=0)
                ax.text((k1s if path == 'tolerance' else k2s) + 0.15, 0.5, f'({k1s},{k2s})', fontsize=5.5,
                        color=S.INK2, rotation=90, va='center')
        # attribution of the separation gain from instantaneous updating to the selected architecture
        ax = fig.add_subplot(gs[2, j])
        a = attribution(p, q, (0, 0), L.SELECTED[n])
        b = attribution(p, q, (1, 1), L.SELECTED[n])
        rows_att.append(dict(norm=n, base='(0,0)', **a)); rows_att.append(dict(norm=n, base='(1,1)', **b))
        xs = np.array([0, 1, 2.6, 3.6])
        for k, (base, at) in enumerate((('(0,0)', a), ('(1,1)', b))):
            x0 = 2.6 * k
            for m, comp in enumerate(('coop', 'def')):
                col = S.STRAT['DISC'] if comp == 'coop' else S.STRAT['ALLD']
                ax.bar(x0 + m - 0.18, at[f'{comp}_direct'], width=0.34, color='white', edgecolor=col, hatch='//////', linewidth=0.6)
                ax.bar(x0 + m + 0.18, at[f'{comp}_total'], width=0.34, color=col, edgecolor='white', linewidth=0.4)
        ax.axhline(0, color=S.AXIS, lw=0.6)
        ax.set_xticks(xs); ax.set_xticklabels(['coop.', 'defect.'] * 2, fontsize=5.5)
        ax.set_ylim(-0.25, 1.15)
        for k, base in enumerate(('from (0,0)', 'from (1,1)')):
            ax.text(2.6 * k + 0.5, 1.14, base, ha='center', va='top', fontsize=5.5, color=S.INK2)
        ax.axvline(1.8, color=S.AXIS, lw=0.5)
        ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
        if j == 0:
            ax.set_ylabel('Gain in separation $\\Delta r$')
            S.panel_label(ax, 'c', x=-0.36)
    pd.DataFrame(rows_att).to_csv(os.path.join(DATA, 'a2_attribution_selected.csv'), index=False)
    h = [Line2D([], [], color=S.STRAT[s], lw=1.2, label=s) for s in ('ALLC', 'DISC', 'ALLD')]
    h += [Line2D([], [], color=S.INK2, lw=1.2, marker='o', ms=2.6, label='self-consistent (total)'),
          Line2D([], [], color=S.INK2, lw=0.9, ls=(0, (2.5, 1.5)), label='inputs frozen at the reference (direct)')]
    fig.legend(handles=h, loc='upper center', bbox_to_anchor=(0.52, 1.0), ncol=5, fontsize=6)
    h2 = [Patch(facecolor='white', edgecolor=S.INK2, hatch='//////', label='direct'),
          Patch(facecolor=S.INK2, label='with feedback'),
          Patch(facecolor=S.STRAT['DISC'], label='protection of cooperators, ½(Δ$r_{\\mathrm{ALLC}}$+Δ$r_{\\mathrm{DISC}}$)'),
          Patch(facecolor=S.STRAT['ALLD'], label='exclusion of defectors, −Δ$r_{\\mathrm{ALLD}}$')]
    fig.legend(handles=h2, loc='lower center', bbox_to_anchor=(0.52, -0.035), ncol=4, fontsize=5.8)
    S.save(fig, os.path.join(FIG, 'R3_direct_and_feedback_effects'))
    print('saved R3')


if __name__ == '__main__':
    main()

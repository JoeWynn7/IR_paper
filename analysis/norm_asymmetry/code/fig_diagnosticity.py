"""Figure R1: what each norm makes of cooperators and defectors - sources and diagnostic value of
assessments, in identical environments and in the self-consistent stationary states."""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
import figstyle as S
DATA = os.path.join(HERE, '..', 'data'); FIG = os.path.join(HERE, '..', 'figures')


def stack_rows(df):
    """rows for ALLC, DISC, ALLD with grouped causes"""
    out = []
    for s in ('ALLC', 'DISC', 'ALLD'):
        r = df[df.strategy == s].iloc[0]
        out.append(dict(strategy=s, errors=r.assessment_error + r.implementation_error,
                        refuse_good_disagree=r.refuse_good_disagree, refuse_bad_condemned=r.refuse_bad_condemned,
                        help_bad=r.help_bad, refuse_bad_approved=r.refuse_bad_approved, total=r.misleading))
    return out


def main():
    S.setup()
    fx = pd.read_csv(os.path.join(DATA, 'a1_fixed_environments.csv'))
    st = pd.read_csv(os.path.join(DATA, 'a1_stationary_equal.csv'))
    br = pd.read_csv(os.path.join(DATA, 'a1_base_rate.csv'))
    fig = plt.figure(figsize=(S.WIDTH, 6.3))
    gs = fig.add_gridspec(3, 4, height_ratios=[1.15, 1, 1.1], hspace=0.78, wspace=0.34,
                          left=0.07, right=0.985, top=0.955, bottom=0.10)
    causes = list(S.CAUSE)
    for j, n in enumerate(L.NORM_ORDER):
        # ---------------- row a: causes of discrimination-undermining assessments
        ax = fig.add_subplot(gs[0, j])
        ideal = stack_rows(fx[(fx.environment == 'ideal') & (fx.norm == n)])
        k1, k2 = L.SELECTED[n]
        stat = stack_rows(st[(st.norm == n) & (st.k1 == k1) & (st.k2 == k2)])
        xs = [0, 1, 2, 3.6, 4.6, 5.6]
        for x, row in zip(xs, ideal + stat):
            bottom = 0.0
            for c in causes:
                h = row[c]
                if h > 0:
                    ax.bar(x, h, bottom=bottom, width=0.78, color=S.CAUSE[c], edgecolor='white', linewidth=0.6)
                bottom += h
        ax.set_xticks(xs)
        ax.set_xticklabels(['ALLC', 'DISC', 'ALLD'] * 2, fontsize=5, rotation=90)
        ax.tick_params(axis='x', length=0, pad=2)
        ax.set_ylim(0, 0.5)
        ax.set_xlim(-0.6, 6.2)
        ax.text(1, 0.495, 'identical\nenvironment', ha='center', va='top', fontsize=5.5, color=S.INK2)
        ax.text(4.6, 0.495, f'stationary\n({k1},{k2})', ha='center', va='top', fontsize=5.5, color=S.INK2)
        ax.axvline(2.8, color=S.AXIS, lw=0.5)
        ax.set_title(S.NORM_NAME[n], fontsize=7, fontweight='bold', pad=4)
        ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
        if j == 0:
            ax.set_ylabel('Misleading assessment\n(− for ALLC, DISC; + for ALLD)')
            S.panel_label(ax, 'a', x=-0.42)
        # ---------------- row b: log-likelihood ratios against the base rate of defectors
        ax = fig.add_subplot(gs[1, j])
        b = br[(br.norm == n) & (br.strategy == 'summary')].sort_values('f_ALLD')
        ax.plot(b.f_ALLD, b.Dp_coop, color=S.POS, lw=1.2)
        ax.plot(b.f_ALLD, b.Dm_coop, color=S.NEG, lw=1.2)
        ax.set_ylim(0, 4.2); ax.set_xlim(0, 0.9)
        ax.set_xlabel('Frequency of ALLD, $f_{\\mathrm{ALLD}}$')
        ax.yaxis.grid(True, color=S.GRID, lw=0.4); ax.set_axisbelow(True)
        yp = float(np.interp(0.6, b.f_ALLD, b.Dp_coop)); ym = float(np.interp(0.6, b.f_ALLD, b.Dm_coop))
        ax.text(0.62, yp + (0.22 if yp >= ym else -0.42), 'positive', color=S.POS, fontsize=6)
        ax.text(0.62, ym + (0.22 if ym > yp else -0.42), 'negative', color=S.NEG, fontsize=6)
        if j == 0:
            ax.set_ylabel('Diagnostic value,\nln likelihood ratio')
            S.panel_label(ax, 'b', x=-0.42)
        # ---------------- row c: stationary diagnosticity for every architecture with K <= 8
        ax = fig.add_subplot(gs[2, j])
        s = st[(st.norm == n) & (st.strategy == 'summary') & (st.K <= 8)].copy()
        s['share'] = np.where(s.K > 0, s.k1 / s.K.clip(lower=1), 0.5)
        lim = (-1.2, 4.3)
        ax.plot(lim, lim, color=S.AXIS, lw=0.6, ls='--', zorder=0)
        sc = ax.scatter(s.Dm_coop, s.Dp_coop, c=s.share, cmap=S.ALLOC_CMAP, vmin=0, vmax=1, s=10,
                        edgecolors='white', linewidths=0.4, zorder=2)
        s0 = s[(s.k1 == 0) & (s.k2 == 0)].iloc[0]
        ax.scatter([s0.Dm_coop], [s0.Dp_coop], s=26, facecolors='none', edgecolors=S.INK, linewidths=0.7, marker='s', zorder=3)
        ss = s[(s.k1 == k1) & (s.k2 == k2)].iloc[0]
        ax.scatter([ss.Dm_coop], [ss.Dp_coop], s=60, marker='*', facecolors='none', edgecolors=S.INK, linewidths=0.7, zorder=4)
        ax.set_xlim(*lim); ax.set_ylim(*lim); ax.set_aspect('equal')
        ax.set_xlabel('Negative assessments, ln LR$^-$')
        ax.text(lim[0] + 0.15, lim[1] - 0.15, 'positive more\ndiagnostic', fontsize=5.5, color=S.INK2, va='top')
        ax.text(lim[1] - 0.15, lim[0] + 0.15, 'negative more\ndiagnostic', fontsize=5.5, color=S.INK2, ha='right')
        if j == 0:
            ax.set_ylabel('Positive assessments, ln LR$^+$')
            S.panel_label(ax, 'c', x=-0.42)
    # legends
    handles = [Patch(facecolor=S.CAUSE[c], edgecolor='none', label=S.CAUSE_LABEL[c].replace('\n', ' ')) for c in causes]
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.53, 0.693), ncol=3, fontsize=5.5,
               handlelength=1.0, columnspacing=1.0)
    cax = fig.add_axes([0.30, 0.018, 0.22, 0.008])
    cb = fig.colorbar(sc, cax=cax, orientation='horizontal')
    cb.set_ticks([0, 0.5, 1]); cb.set_ticklabels(['strictness only', 'balanced', 'tolerance only'])
    cb.ax.tick_params(labelsize=5.5, length=1.5); cb.outline.set_linewidth(0.4)
    cax.set_title('Share of states on the warning path, $k_1/K$', fontsize=5.5, pad=2)
    fig.legend(handles=[Line2D([], [], marker='s', ls='none', mfc='none', mec=S.INK, ms=4, label='instantaneous (0,0)'),
                        Line2D([], [], marker='*', ls='none', mfc='none', mec=S.INK, ms=6, label='selected architecture')],
               loc='lower left', bbox_to_anchor=(0.58, 0.0), ncol=2, fontsize=5.5)
    S.save(fig, os.path.join(FIG, 'R1_assessment_diagnosticity'))
    print('saved R1')


if __name__ == '__main__':
    main()

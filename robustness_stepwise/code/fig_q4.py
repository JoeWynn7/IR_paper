"""Supplementary figure (Q4): tolerance strength and opportunistic discriminators under both updating rules.

a  invasion payoff Lambda(delta) of O-DISC under SJ (Fig. 5a analogue): one-step inertia (identical chains), the main
   model's pair (4,3) with alpha = 1 and alpha = 0.8, direct reset and stepwise; open circles mark zero crossings.
b  secure tolerance strengths at b/c = 5 for every norm: shading = intended cooperation of the high resident, outline =
   secure interval, open circle = excluded fold endpoint.
c  SJ (4,3): upper end delta_c of the invasion window and resident intended cooperation versus alpha (Fig. 5b analogue).
d-g secure region in the (alpha, b/c) plane for the main model's pairs under both rules.
Inputs: ../data/q4/*.csv (analysis_q4.py). Output: ../figures/SFig_q4_tolerance.{pdf,svg,png}
"""
import os, sys, json
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import style as S

Q4 = os.path.join(HERE, '..', 'data', 'q4')
FIG = os.path.join(HERE, '..', 'figures')
NORMS = ['SC', 'SH', 'SJ', 'SS']
COOP = LinearSegmentedColormap.from_list('coop', ['#F5F7F1', '#ACCCB8', '#447C67'])


def panel_a(ax, cur):
    ax.axhline(0, color=S.REF, lw=S.LW_REF)
    spec = [('one_step', 'reset', S.C_ONE, '-', 'One-step (both rules)'),
            ('multistep_full', 'reset', S.C_RESET, '-', r'(4,3), $\alpha=1$, direct reset'),
            ('multistep_full', 'stepwise', S.C_STEP, '-', r'(4,3), $\alpha=1$, stepwise'),
            ('multistep_adjusted', 'reset', S.C_RESET_DARK, (0, (3, 1.5)), r'(4,3), $\alpha=0.8$, direct reset'),
            ('multistep_adjusted', 'stepwise', S.C_STEP_DARK, (0, (3, 1.5)), r'(4,3), $\alpha=0.8$, stepwise')]
    for mech, rule, col, ls, lab in spec:
        g = cur[(cur.mechanism == mech) & (cur.rule == rule)].sort_values('delta')
        ax.plot(g.delta, g.Lambda, color=col, ls=ls, lw=1.0, label=lab)
        dc = g.delta_c.iloc[0]
        if dc > 0:
            ax.plot(dc, 0, 'o', ms=3, mfc='white', mec=col, mew=0.7, zorder=5)
    ax.set(xlim=(0, 1), ylim=(-0.15, 0.26), xticks=[0, .25, .5, .75, 1], yticks=[-.1, 0, .1, .2],
           xlabel=r'Opportunistic defection, $\delta$', ylabel=r'Invasion payoff, $\Lambda(\delta)$')
    ax.set_xticklabels(['0\nDISC', '0.25', '0.5', '0.75', '1\nALLD'])
    ax.legend(loc='upper right', fontsize=S.FS_SMALL - 0.5, handlelength=2.0, labelspacing=0.25, borderaxespad=0.1)
    ax.set_title(r'Stern Judging, $b/c=5$', pad=3)


def panel_b(ax, prof, sec):
    rows = []
    for norm in NORMS:
        archs = [('one_step', 'reset', 'one-step (1,1)')]
        sel = sec[(sec.norm == norm) & (sec.architecture == 'reset_selected')]
        k1, k2 = int(sel.k1.iloc[0]), int(sel.k2.iloc[0])
        archs += [('reset_selected', 'reset', f'({k1},{k2}) reset'), ('reset_selected', 'stepwise', f'({k1},{k2}) stepwise')]
        ss = sec[(sec.norm == norm) & (sec.architecture == 'stepwise_selected')]
        if len(ss) and (int(ss.k1.iloc[0]), int(ss.k2.iloc[0])) != (k1, k2):
            archs.append(('stepwise_selected', 'stepwise', f'({int(ss.k1.iloc[0])},{int(ss.k2.iloc[0])}) stepwise'))
        rows.append((norm, archs))
    y = 0
    yt, yl = [], []
    for norm, archs in rows:
        for arch, rule, lab in archs:
            g = prof[(prof.norm == norm) & (prof.architecture == arch) & (prof.rule == rule)].sort_values('alpha')
            a, r = g.alpha.to_numpy(), g.r_R.to_numpy()
            edges = np.r_[0, (a[:-1] + a[1:]) / 2, 1]
            ax.pcolormesh(edges, [y - .32, y + .32], r[None, :], cmap=COOP, norm=Normalize(0, 1), shading='flat',
                          rasterized=True)
            for I in sec[(sec.norm == norm) & (sec.architecture == arch) & (sec.rule == rule)].itertuples():
                if not np.isfinite(I.alpha_lower):
                    continue
                ax.add_patch(Rectangle((I.alpha_lower, y - .32), I.alpha_upper - I.alpha_lower, .64, fill=False,
                                       ec=S.RULE_COLOR[rule] if arch != 'one_step' else S.C_ONE, lw=0.9, zorder=4))
                if not I.lower_included:
                    ax.plot(I.alpha_lower, y, 'o', ms=2.6, mfc='white', mec=S.INK, mew=0.5, zorder=5)
                if not I.upper_included:
                    ax.plot(I.alpha_upper, y, 'o', ms=2.6, mfc='white', mec=S.INK, mew=0.5, zorder=5)
            yt.append(y); yl.append(lab)
            y += 1
        ax.text(-0.02, y - len(archs) / 2 - 0.5, norm, ha='right', va='center', fontsize=S.FS_LABEL, fontweight='bold',
                transform=ax.get_yaxis_transform())
        y += 0.5
    ax.axvline(0.8, color=S.REF, lw=0.4, ls=(0, (2, 2)), zorder=6)
    ax.set(xlim=(0, 1), ylim=(y - 0.5, -0.6), xticks=np.linspace(0, 1, 6), yticks=yt,
           xlabel=r'Tolerance strength, $\alpha$')
    ax.set_yticklabels(yl, fontsize=S.FS_SMALL - 0.5)
    ax.tick_params(axis='y', length=0, pad=14)
    ax.spines[['left', 'top', 'right']].set_visible(False)
    ax.set_title(r'Secure tolerance strengths, $b/c=5$', pad=3)


def panel_c(top, bot, prof):
    for rule in ('reset', 'stepwise'):
        g = prof[(prof.norm == 'SJ') & (prof.architecture == 'reset_selected') & (prof.rule == rule)].sort_values('alpha')
        col = S.RULE_COLOR[rule]
        a, r, dc = g.alpha.to_numpy(), g.r_R.to_numpy(), g.delta_c.to_numpy()
        jump = np.flatnonzero(np.abs(np.diff(r)) > 0.05)
        cut = jump[-1] + 1 if len(jump) else 0
        for seg in (slice(0, cut), slice(cut, None)):
            top.plot(a[seg], dc[seg], color=col, lw=1.0)
            bot.plot(a[seg], r[seg], color=col, lw=1.0)
        sec = g[g.secure.astype(bool)]
        if len(sec):
            top.axvspan(sec.alpha.min(), sec.alpha.max(), color=col, alpha=0.12, lw=0)
            bot.axvspan(sec.alpha.min(), sec.alpha.max(), color=col, alpha=0.12, lw=0)
    top.set(xlim=(0, 1), ylim=(-0.03, 1.05), yticks=[0, .5, 1], ylabel=r'$\delta_c$')
    top.set_xticklabels([])
    bot.set(xlim=(0, 1), ylim=(0.3, 1.02), yticks=[.4, .7, 1], xlabel=r'Tolerance strength, $\alpha$',
            ylabel=r'$\rho_{\rm int}$ of residents')
    top.set_title(r'Stern Judging, $(k_1,k_2)=(4,3)$', pad=3)
    top.legend(handles=[Line2D([], [], color=S.C_RESET, lw=1, label='Direct reset'),
                        Line2D([], [], color=S.C_STEP, lw=1, label='Stepwise')], loc='center right',
               fontsize=S.FS_SMALL - 0.5, handlelength=1.5)


def panel_bc(ax, bnd, norm, first):
    for rule in ('reset', 'stepwise'):
        g = bnd[(bnd.norm == norm) & (bnd.architecture == 'reset_selected') & (bnd.rule == rule)].sort_values('b_over_c')
        col = S.RULE_COLOR[rule]
        ok = g.alpha_lower.notna()
        ax.fill_betweenx(g.b_over_c[ok], g.alpha_lower[ok], g.alpha_upper[ok], color=col, alpha=0.18, lw=0)
        ax.plot(g.alpha_lower[ok], g.b_over_c[ok], color=col, lw=0.9)
        ax.plot(g.alpha_upper[ok], g.b_over_c[ok], color=col, lw=0.9)
    ax.scatter([0.8], [5], s=10, facecolors='white', edgecolors=S.INK, lw=0.6, zorder=6)
    k = bnd[(bnd.norm == norm) & (bnd.architecture == 'reset_selected')].iloc[0]
    ax.set(xlim=(0, 1), ylim=(2, 8), xticks=[0, .5, 1], yticks=[2, 5, 8], xlabel=r'$\alpha$')
    ax.set_title(f'{norm} ({int(k.k1)},{int(k.k2)})', pad=2)
    if first:
        ax.set_ylabel(r'$b/c$')
    else:
        ax.set_yticklabels([])


if __name__ == '__main__':
    S.apply()
    cur = pd.read_csv(os.path.join(Q4, 'odisc_curves_SJ.csv'))
    prof = pd.read_csv(os.path.join(Q4, 'alpha_profiles.csv'))
    sec = pd.read_csv(os.path.join(Q4, 'secure_intervals.csv'))
    bnd = pd.read_csv(os.path.join(Q4, 'bc_alpha_boundaries.csv'))
    H = 4.55
    fig = plt.figure(figsize=(S.FIG_WIDTH, H))
    axa = S.add_axes_in(fig, 0.45, 2.55, 2.25, 1.75)
    panel_a(axa, cur); S.panel_letter(axa, 'a', dx=28)
    nrows = sum(3 + int(len(sec[(sec.norm == n) & (sec.architecture == 'stepwise_selected')]) > 0 and
                        tuple(sec[(sec.norm == n) & (sec.architecture == 'stepwise_selected')][['k1', 'k2']].iloc[0])
                        != tuple(sec[(sec.norm == n) & (sec.architecture == 'reset_selected')][['k1', 'k2']].iloc[0]))
                for n in NORMS)
    axb = S.add_axes_in(fig, 4.05, 2.35, 2.55, 1.95)
    panel_b(axb, prof, sec); S.panel_letter(axb, 'b', dx=88)
    cax = S.add_axes_in(fig, 6.75, 2.6, 0.07, 1.3)
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=Normalize(0, 1), cmap=COOP), cax=cax, ticks=[0, .5, 1])
    cb.set_label(r'$\rho_{\rm int}$ of residents', labelpad=2); cb.outline.set_linewidth(.4)
    top = S.add_axes_in(fig, 0.45, 1.13, 2.25, 0.62)
    bot = S.add_axes_in(fig, 0.45, 0.38, 2.25, 0.68)
    panel_c(top, bot, prof); S.panel_letter(top, 'c', dx=28)
    for i, norm in enumerate(NORMS):
        ax = S.add_axes_in(fig, 3.25 + i * 0.98, 0.38, 0.84, 1.37)
        panel_bc(ax, bnd, norm, i == 0)
        if i == 0:
            S.panel_letter(ax, 'd', dx=20)
    fig.legend(handles=[Rectangle((0, 0), 1, 1, fc=S.C_RESET, alpha=0.3, label='Secure region, direct reset'),
                        Rectangle((0, 0), 1, 1, fc=S.C_STEP, alpha=0.3, label='Secure region, stepwise')],
               loc='center', ncol=2, bbox_to_anchor=(5.15 / S.FIG_WIDTH, 2.02 / H), fontsize=S.FS_SMALL,
               handlelength=1.2, columnspacing=1.2)
    S.save(fig, FIG, 'SFig_q4_tolerance')
    print('saved SFig_q4_tolerance')

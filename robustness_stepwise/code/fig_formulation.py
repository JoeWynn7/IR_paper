"""Supplementary figure: direct-reset versus stepwise updating of the inertial record (formulation and maps).

a  state diagrams for (k1, k2) = (2, 2): contrary evidence advances a path identically under both rules; supporting
   evidence resets the whole path (direct reset) or removes one accumulated step (stepwise).
b  reputation maps R(u) at full strengths for the four selected architectures (direct reset solid, stepwise dashed).
c  mean passage times G -> B and B -> G for the Stern Judging architecture (4, 3).
d  maps at alpha = beta = 0: instantaneous updating for direct reset at every depth, but not for stepwise updating
   once a path has depth >= 2.
Output: ../figures/SFig_formulation.{pdf,svg,png}; data: ../data/maps/maps_selected.csv, passage_times_SJ43.csv
"""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rules, style as S

FIG = os.path.join(HERE, '..', 'figures')
DATA = os.path.join(HERE, '..', 'data', 'maps')
SEL = {'SC': (2, 0), 'SH': (3, 0), 'SJ': (4, 3), 'SS': (1, 2)}
NORM_COL = {'SC': '#4E79A7', 'SH': '#B07AA1', 'SJ': '#E15759', 'SS': '#59A14F'}


def node(ax, xy, label, color, r=0.17):
    ax.add_patch(Circle(xy, r, facecolor=color, edgecolor=S.INK, lw=0.5, zorder=3))
    ax.text(*xy, label, ha='center', va='center', fontsize=S.FS_TICK, color='white', fontweight='bold', zorder=4)


def arrow(ax, a, b, color, rad=0.0, lw=0.9, shrink=7.5, z=2, ls='-'):
    ax.add_patch(FancyArrowPatch(a, b, connectionstyle=f'arc3,rad={rad}', arrowstyle='-|>', mutation_scale=6,
                                 color=color, lw=lw, shrinkA=shrink, shrinkB=shrink, zorder=z, linestyle=ls))


def diagram(ax, rule):
    P = {'G': (0.0, 0.0), 'W1': (0.75, 0.55), 'W2': (1.65, 0.55), 'B': (2.4, 0.0), 'S1': (1.65, -0.55), 'S2': (0.75, -0.55)}
    labels = {'G': 'G', 'W1': r'W$_1$', 'W2': r'W$_2$', 'B': 'B', 'S1': r'S$_1$', 'S2': r'S$_2$'}
    cols = {'G': S.C_G, 'B': S.C_B, 'W1': S.C_W, 'W2': S.C_W, 'S1': S.C_S, 'S2': S.C_S}
    for k, xy in P.items():
        node(ax, xy, labels[k], cols[k])
    # contrary evidence (identical under both rules)
    for a, b in (('G', 'W1'), ('W1', 'W2'), ('W2', 'B')):
        arrow(ax, P[a], P[b], S.C_NEG, rad=0.0)
    for a, b in (('B', 'S1'), ('S1', 'S2'), ('S2', 'G')):
        arrow(ax, P[a], P[b], S.C_POS, rad=0.0)
    # self-loops of the established states (outside the node)
    r = 0.17
    for key, col, (a0, a1) in (('G', S.C_POS, (140, 220)), ('B', S.C_NEG, (-40, 40))):
        cx, cy = P[key]
        st = (cx + r * np.cos(np.radians(a0)), cy + r * np.sin(np.radians(a0)))
        en = (cx + r * np.cos(np.radians(a1)), cy + r * np.sin(np.radians(a1)))
        ax.add_patch(FancyArrowPatch(st, en, connectionstyle='arc3,rad=1.6', arrowstyle='-|>', mutation_scale=5,
                                     color=col, lw=0.8, shrinkA=0, shrinkB=0, zorder=2))
    # supporting evidence
    if rule == 'reset':
        arrow(ax, P['W1'], P['G'], S.C_POS, rad=0.45)
        arrow(ax, P['W2'], P['G'], S.C_POS, rad=0.42, lw=1.1)
        arrow(ax, P['S1'], P['B'], S.C_NEG, rad=0.45)
        arrow(ax, P['S2'], P['B'], S.C_NEG, rad=0.42, lw=1.1)
    else:
        arrow(ax, P['W1'], P['G'], S.C_POS, rad=0.45)
        arrow(ax, P['W2'], P['W1'], S.C_POS, rad=0.55, lw=1.1)
        arrow(ax, P['S1'], P['B'], S.C_NEG, rad=0.45)
        arrow(ax, P['S2'], P['S1'], S.C_NEG, rad=0.55, lw=1.1)
    ax.set(xlim=(-0.45, 2.85), ylim=(-1.15, 1.25), aspect='equal')
    ax.axis('off')
    title = 'Direct reset' if rule == 'reset' else 'Stepwise'
    sub = 'supporting assessment resets the path' if rule == 'reset' else 'supporting assessment undoes one step'
    ax.text(1.2, 1.17, title, ha='center', va='top', fontsize=S.FS_LABEL, fontweight='bold', color=S.RULE_COLOR[rule])
    ax.text(1.2, -1.12, sub, ha='center', va='bottom', fontsize=S.FS_SMALL, color=S.INK)


if __name__ == '__main__':
    S.apply()
    os.makedirs(DATA, exist_ok=True)
    u = np.linspace(0, 1, 1001)
    rows = []
    for norm, (k1, k2) in SEL.items():
        for rule in rules.RULES:
            for a in (1.0, 0.0):
                r = u.copy() if (rule == 'reset' and a == 0.0) else rules.response(u, k1, k2, a, a, rule)
                rows.append(pd.DataFrame(dict(norm=norm, k1=k1, k2=k2, rule=rule, alpha=a, beta=a, u=u, R=r)))
    for (k1, k2) in ((2, 0), (0, 2), (2, 2)):
        for rule in rules.RULES:
            r = u.copy() if rule == 'reset' else rules.response(u, k1, k2, 0.0, 0.0, rule)
            rows.append(pd.DataFrame(dict(norm='none', k1=k1, k2=k2, rule=rule, alpha=0.0, beta=0.0, u=u, R=r)))
    maps = pd.concat(rows, ignore_index=True)
    maps.to_csv(os.path.join(DATA, 'maps_selected.csv'), index=False)
    uu = np.linspace(0.02, 0.98, 97)
    pt = pd.DataFrame([dict(u=x, rule=rule, G_to_B=rules.passage_times(x, 4, 3, rule)[0], B_to_G=rules.passage_times(x, 4, 3, rule)[1])
                       for rule in rules.RULES for x in uu])
    pt.to_csv(os.path.join(DATA, 'passage_times_SJ43.csv'), index=False)

    fig = plt.figure(figsize=(S.FIG_WIDTH, 3.55))
    W = S.FIG_WIDTH
    # a: diagrams
    axa1 = S.add_axes_in(fig, 0.20, 1.95, 2.05, 1.50)
    axa2 = S.add_axes_in(fig, 2.40, 1.95, 2.05, 1.50)
    diagram(axa1, 'reset'); diagram(axa2, 'stepwise')
    S.panel_letter(axa1, 'a', dx=10, dy=-6)
    fig.legend(handles=[Line2D([], [], color=S.C_NEG, lw=1.2, label='Negative assessment'),
                        Line2D([], [], color=S.C_POS, lw=1.2, label='Positive assessment')],
               loc='center', bbox_to_anchor=(2.32 / W, 1.84 / 3.55), ncol=2, columnspacing=1.5, handlelength=1.6,
               fontsize=S.FS_SMALL)
    # b: maps at full strength
    axb = S.add_axes_in(fig, 5.05, 2.05, 1.95, 1.35)
    axb.plot([0, 1], [0, 1], color=S.C_NONE, lw=0.6, ls=(0, (2, 2)), zorder=1)
    for norm, (k1, k2) in SEL.items():
        for rule, ls in (('reset', '-'), ('stepwise', (0, (3.2, 1.6)))):
            g = maps[(maps.norm == norm) & (maps.rule == rule) & (maps.alpha == 1.0)]
            axb.plot(g.u, g.R, color=NORM_COL[norm], ls=ls, lw=0.9)
    axb.set(xlim=(0, 1), ylim=(0, 1.01), xticks=[0, .5, 1], yticks=[0, .5, 1], xlabel=r'Positive-assessment probability, $u$',
            ylabel=r'Reputation map, $\mathcal{R}(u)$')
    hs = [Line2D([], [], color=NORM_COL[n], lw=0.9, label=f'{n} ({k1},{k2})') for n, (k1, k2) in SEL.items()]
    axb.legend(handles=hs, loc='lower right', fontsize=S.FS_SMALL - 0.5, handlelength=1.4, labelspacing=0.25,
               borderaxespad=0.0, bbox_to_anchor=(1.02, 0.0))
    S.panel_letter(axb, 'b', dx=24)
    # c: passage times
    axc = S.add_axes_in(fig, 0.55, 0.38, 1.85, 1.10)
    for rule, ls in (('reset', '-'), ('stepwise', (0, (3.2, 1.6)))):
        g = pt[pt.rule == rule]
        axc.plot(g.u, g.G_to_B, color=S.C_W, ls=ls, lw=1.0)
        axc.plot(g.u, g.B_to_G, color=S.C_S, ls=ls, lw=1.0)
    axc.set_yscale('log')
    axc.set(xlim=(0, 1), ylim=(1, 1e9), xticks=[0, .5, 1], yticks=[1, 1e3, 1e6, 1e9],
            xlabel=r'Positive-assessment probability, $u$', ylabel='Mean passage time\n(assessments)')
    axc.text(0.80, 4e7, r'G$\to$B', color=S.C_W, fontsize=S.FS_SMALL, ha='center')
    axc.text(0.20, 4e7, r'B$\to$G', color=S.C_S, fontsize=S.FS_SMALL, ha='center')
    axc.text(0.5, 3e8, r'$(k_1,k_2)=(4,3)$', fontsize=S.FS_SMALL, ha='center')
    axc.legend(handles=[Line2D([], [], color=S.INK, lw=0.9, ls='-', label='Direct reset'),
                        Line2D([], [], color=S.INK, lw=0.9, ls=(0, (3.2, 1.6)), label='Stepwise')],
               loc='upper center', bbox_to_anchor=(0.5, 0.80), fontsize=S.FS_SMALL - 0.5, handlelength=2.0,
               labelspacing=0.25)
    S.panel_letter(axc, 'c', dx=30)
    # d: alpha = beta = 0
    axd = S.add_axes_in(fig, 2.95, 0.38, 1.45, 1.10)
    axd.plot([0, 1], [0, 1], color=S.C_RESET, lw=1.1, label='Direct reset (any depth)')
    for (k1, k2), col in (((2, 0), S.C_W), ((0, 2), S.C_S), ((2, 2), '#7F7F7F')):
        g = maps[(maps.norm == 'none') & (maps.k1 == k1) & (maps.k2 == k2) & (maps.rule == 'stepwise')]
        axd.plot(g.u, g.R, color=col, ls=(0, (3.2, 1.6)), lw=1.0, label=f'Stepwise ({k1},{k2})')
    axd.set(xlim=(0, 1), ylim=(0, 1), xticks=[0, .5, 1], yticks=[0, .5, 1], xlabel=r'$u$', ylabel=r'$\mathcal{R}(u)$')
    axd.text(0.03, 0.97, r'$\alpha=\beta=0$', fontsize=S.FS_SMALL, va='top')
    axd.legend(loc='upper left', bbox_to_anchor=(0.0, 0.88), fontsize=S.FS_SMALL - 0.5, handlelength=1.8,
               labelspacing=0.25, borderaxespad=0.1)
    S.panel_letter(axd, 'd', dx=22)
    # e: difference stepwise - reset at full strength
    axe = S.add_axes_in(fig, 5.05, 0.38, 1.95, 1.10)
    axe.axhline(0, color=S.REF, lw=S.LW_REF, ls=(0, (3, 2)))
    for norm, (k1, k2) in SEL.items():
        a_ = maps[(maps.norm == norm) & (maps.rule == 'reset') & (maps.alpha == 1.0)].R.to_numpy()
        b_ = maps[(maps.norm == norm) & (maps.rule == 'stepwise') & (maps.alpha == 1.0)].R.to_numpy()
        axe.plot(u, b_ - a_, color=NORM_COL[norm], lw=0.9)
    axe.set(xlim=(0, 1), xticks=[0, .5, 1], xlabel=r'Positive-assessment probability, $u$',
            ylabel=r'$\widetilde{\mathcal{R}}(u)-\mathcal{R}(u)$')
    S.panel_letter(axe, 'e', dx=30)
    S.save(fig, FIG, 'SFig_formulation')
    print('saved SFig_formulation')

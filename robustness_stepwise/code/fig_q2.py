"""Supplementary figure (Q2): strategy dynamics under stepwise updating (Fig. 3c analogue).

Rows: (a) direct reset at the depth pairs selected for the main model (Fig. 3c, recomputed with the same pipeline),
(b) stepwise updating at the same pairs, (c) stepwise updating at the pairs selected by the same recognition criteria
under stepwise updating (only norms whose selection differs; otherwise the row is omitted).
Rows a and b of Fig. 3 (no inertia, one-step inertia) are identical under both rules and are not repeated.
Streamlines: replicator field with all-good relaxed reputations. Shading: cooperative basin from a triangular lattice of
1,711 interior starts. Filled/open circles: stable/unstable equilibria; diamonds: folds of the selected reputation branch
on an edge (the field is discontinuous there). Percentages: intended cooperation at stable cooperative equilibria;
omega_C and rho-bar: basin and mean realized cooperation over the 512 area-uniform starts of Figs. 3-4.
Output: ../figures/SFig_q2_dynamics.{pdf,svg,png}
"""
import os, sys, json
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, RegularPolygon
import matplotlib.tri as mtri

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import style as S

Q2 = os.path.join(HERE, '..', 'data', 'q2')
FIG = os.path.join(HERE, '..', 'figures')
SQRT3 = np.sqrt(3.0)
HEIGHT = SQRT3 / 2
NORMS = ['SC', 'SH', 'SJ', 'SS']
SEL_RESET = {'SC': (2, 0), 'SH': (3, 0), 'SJ': (4, 3), 'SS': (1, 2)}
FILL = {'reset': '#F5D3C9', 'stepwise': '#CBEBDF'}


def xy(f):
    f = np.atleast_2d(f)
    return np.column_stack((f[:, 0] + 0.5 * f[:, 2], HEIGHT * f[:, 2]))


def draw(ax, path, rule):
    z = np.load(path)
    color = S.RULE_COLOR[rule]
    # basin shading on the lattice, extended to the boundary by nearest interior class
    st, rho = z['starts'], z['rho']
    L = int(round(1 / st[:, 0].min()))
    allp = np.array([(i / L, j / L, 1 - (i + j) / L) for i in range(L + 1) for j in range(L + 1 - i)])
    cls = np.zeros(len(allp))
    P0 = xy(st)
    coop = (rho >= 0.01).astype(float)
    for q, f in enumerate(allp):
        d2 = ((P0 - xy(f)) ** 2).sum(1)
        cls[q] = coop[np.argmin(d2)]
    Pa = xy(allp)
    tri = mtri.Triangulation(Pa[:, 0], Pa[:, 1])
    ax.tricontourf(tri, cls, levels=[0.5, 1.5], colors=[FILL[rule]], zorder=0)
    ax.tricontour(tri, cls, levels=[0.5], colors=[color], linewidths=0.5, zorder=1)
    # streamlines
    x, y, inside, rhs = z['x'], z['y'], z['inside'], z['rhs']
    U, V = np.full(inside.shape, np.nan), np.full(inside.shape, np.nan)
    U[inside] = 0.5 * (rhs[:, 0] - rhs[:, 1])
    V[inside] = -0.5 * SQRT3 * (rhs[:, 0] + rhs[:, 1])
    seeds = xy(np.array([(i / 20, j / 20, 1 - (i + j) / 20) for i in range(21) for j in range(21 - i)]))
    seeds[:, 0] = np.clip(seeds[:, 0], x[0] + 1e-9, x[-1] - 1e-9)
    seeds[:, 1] = np.clip(seeds[:, 1], y[0] + 1e-9, y[-1] - 1e-9)
    ax.streamplot(x, y, np.ma.masked_invalid(U), np.ma.masked_invalid(V), start_points=seeds, color='#6E6E6E',
                  linewidth=0.3, arrowsize=0.4, arrowstyle='-|>', minlength=0.06, maxlength=2.8,
                  integration_direction='both', broken_streamlines=True, zorder=2)
    ax.plot([0, 1, .5, 0], [0, 0, HEIGHT, 0], color=S.INK, lw=0.6, zorder=6)
    for fo in json.loads(str(z['edge_folds'])):
        p = xy(np.array(fo['f']))[0]
        ax.add_patch(RegularPolygon(p, 4, radius=0.026, orientation=0, facecolor='white', edgecolor=color, lw=0.8, zorder=8))
    eqs = json.loads(str(z['equilibria']))
    for e in eqs:
        p = xy(np.array(e['f']))[0]
        ax.add_patch(Circle(p, 0.019, facecolor=color if e['stable'] else 'white', edgecolor=color, lw=0.8, zorder=9))
        if e['stable'] and e['rho_int'] > 0.01:
            txt = f"{100 * e['rho_int']:.2f}%".replace('100.00%', '100%')
            if e['location'] == 'DISC':
                ax.annotate(txt, p, xytext=(9, -2), textcoords='offset points', fontsize=S.FS_SMALL, color=color,
                            ha='left', va='center')
            else:
                ax.annotate(txt, p, xytext=(4, 6), textcoords='offset points', fontsize=S.FS_SMALL, color=color,
                            ha='left', va='bottom')
    hr = z['halton_rho']
    ax.text(0.0, HEIGHT + 0.01, rf"$\omega_C={np.mean(hr >= 0.01):.3f}$" + "\n" + rf"$\bar\rho={hr.mean():.3f}$",
            fontsize=S.FS_SMALL, ha='left', va='top', color=S.INK)
    ax.text(0.0, -0.04, 'ALLD', ha='center', va='top', fontsize=S.FS_SMALL)
    ax.text(1.0, -0.04, 'ALLC', ha='center', va='top', fontsize=S.FS_SMALL)
    ax.text(0.5, HEIGHT + 0.03, 'DISC', ha='center', va='bottom', fontsize=S.FS_SMALL)
    ax.set(xlim=(-0.12, 1.12), ylim=(-0.20, HEIGHT + 0.10), aspect='equal')
    ax.axis('off')


def stepwise_selected():
    p = os.path.join(HERE, '..', 'data', 'recognition', 'selected_architectures.csv')
    if not os.path.exists(p):
        return {}
    s = pd.read_csv(p)
    s = s[s.rule == 'stepwise'].dropna(subset=['k1'])
    return {r.norm: (int(r.k1), int(r.k2)) for r in s.itertuples()}


if __name__ == '__main__':
    S.apply()
    step = stepwise_selected()
    rows = [('reset', SEL_RESET, 'Direct reset\n(main model)'), ('stepwise', SEL_RESET, 'Stepwise,\nsame depths')]
    if any(step.get(n, SEL_RESET[n]) != SEL_RESET[n] for n in NORMS):
        rows.append(('stepwise', {n: step.get(n) for n in NORMS}, 'Stepwise,\nstepwise-selected\ndepths'))
    nrow = len(rows)
    H = 0.25 + 1.72 * nrow
    fig = plt.figure(figsize=(S.FIG_WIDTH, H))
    for r, (rule, sel, label) in enumerate(rows):
        for c, norm in enumerate(NORMS):
            ax = S.add_axes_in(fig, 0.42 + c * 1.67, H - 0.22 - (r + 1) * 1.72 + 0.06, 1.62, 1.62)
            pair = sel.get(norm)
            if pair is None or (r == 2 and pair == SEL_RESET[norm]):
                ax.axis('off')
                if r == 2:
                    ax.text(0.5, 0.5, f'same pair as above\n({SEL_RESET[norm][0]},{SEL_RESET[norm][1]})', ha='center',
                            va='center', fontsize=S.FS_SMALL, color='#777777', transform=ax.transAxes)
                continue
            draw(ax, os.path.join(Q2, f'simplex_{rule}_{norm}_{pair[0]}_{pair[1]}.npz'), rule)
            ax.text(0.5, -0.11, rf'$(k_1,k_2)=({pair[0]},{pair[1]})$', ha='center', va='top', fontsize=S.FS_SMALL,
                    transform=ax.transData)
            if r == 0:
                ax.set_title(S.NORM_NAMES[norm], pad=2)
            if c == 0:
                ax.text(-0.36, 0.45, label, rotation=90, ha='center', va='center', fontsize=S.FS_LABEL,
                        color=S.RULE_COLOR[rule], transform=ax.transData)
                S.panel_letter(ax, 'abc'[r], dx=6, dy=-4)
    S.save(fig, FIG, 'SFig_q2_dynamics')
    print('saved SFig_q2_dynamics with', nrow, 'rows')

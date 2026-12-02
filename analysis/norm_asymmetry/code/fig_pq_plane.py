"""Figure R5: the whole plane of second-order norms (p, q) - diagnostic asymmetry, floor of discriminators'
assessments, and the direction of the optimal allocation with and without feedback, and for cooperation."""
import os, sys
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
import figstyle as S
DATA = os.path.join(HERE, '..', 'data'); FIG = os.path.join(HERE, '..', 'figures')
CORNERS = {'SC': (1, 0), 'SH': (0, 0), 'SJ': (0, 1), 'SS': (1, 1)}
DIAG_CMAP = LinearSegmentedColormap.from_list('diag', ['#a32a63', S.NEG, '#f6c6db', '#efefef', '#bcd8f6', S.POS, '#11477f'])
SEQ = LinearSegmentedColormap.from_list('seq', ['#f4f4f4', '#9dc8f7', '#257de0', '#0e3d7e'])


def share_tables():
    d = pd.read_csv(os.path.join(DATA, 'a4_pq_meanfield.csv'))
    rows = []
    for (p, q), g in d[d.K >= 1].groupby(['p', 'q']):
        r = dict(p=p, q=q, dD=g.Dp_ideal.iloc[0] - g.Dm_ideal.iloc[0], floor=g.u_floor.iloc[0])
        for tag, Ks in (('all', range(1, 9)), ('35', (3, 5))):
            sd, ss = [], []
            for K in Ks:
                x = g[g.K == K]
                sd.append(x.loc[x.diag_only.idxmax(), 'k1'] / K); ss.append(x.loc[x.sep_mf.idxmax(), 'k1'] / K)
            r[f'diag_{tag}'] = np.mean(sd); r[f'sep_{tag}'] = np.mean(ss)
        rows.append(r)
    s = pd.DataFrame(rows)
    s.to_csv(os.path.join(DATA, 'a4_pq_shares.csv'), index=False)
    ev = None
    f = os.path.join(DATA, 'scan_pq.csv')
    if os.path.exists(f):
        e = pd.read_csv(f).drop_duplicates(['p', 'q', 'k1', 'k2'], keep='last')
        rr = []
        for (p, q), g in e[e.K.isin([3, 5])].groupby(['p', 'q']):
            if len(g) < 10:
                continue
            sh = [g[g.K == K].loc[g[g.K == K].mean_cooperation.idxmax(), 'k1'] / K for K in (3, 5)]
            sp = [g[g.K == K].loc[g[g.K == K].Dr.idxmax(), 'k1'] / K for K in (3, 5)]
            rr.append(dict(p=p, q=q, coop_35=np.mean(sh), sep_35_check=np.mean(sp),
                           coop_best=g.mean_cooperation.max()))
        ev = pd.DataFrame(rr)
        ev.to_csv(os.path.join(DATA, 'scan_pq_shares.csv'), index=False)
    return s, ev


def grid(s, col):
    ps = np.sort(s.p.unique()); qs = np.sort(s.q.unique())
    M = s.pivot(index='q', columns='p', values=col).loc[qs, ps].values
    return ps, qs, M


def show(ax, s, col, cmap, norm=None, vmin=None, vmax=None, contour=None, title=''):
    ps, qs, M = grid(s, col)
    dp = ps[1] - ps[0]; dq = qs[1] - qs[0]
    im = ax.imshow(M, origin='lower', cmap=cmap, norm=norm, vmin=vmin, vmax=vmax, interpolation='nearest',
                   extent=(ps[0] - dp / 2, ps[-1] + dp / 2, qs[0] - dq / 2, qs[-1] + dq / 2), aspect='equal')
    if contour is not None and len(ps) > 6:
        ax.contour(ps, qs, M, levels=[contour], colors=S.INK, linewidths=0.7)
    for n, (p, q) in CORNERS.items():
        ax.text(p + (-0.04 if p == 1 else 0.04), q + (-0.05 if q == 1 else 0.05), n, fontsize=6, fontweight='bold',
                ha='right' if p == 1 else 'left', va='top' if q == 1 else 'bottom', color=S.INK)
    ax.set_xticks([0, 0.5, 1]); ax.set_yticks([0, 0.5, 1])
    ax.set_xlabel('$p$: help to a bad recipient approved')
    ax.set_title(title, fontsize=6.5, pad=3)
    return im


def cbar(fig, ax, im, label, ticks=None, ticklabels=None):
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    if ticks is not None:
        cb.set_ticks(ticks)
    if ticklabels is not None:
        cb.set_ticklabels(ticklabels)
    cb.ax.tick_params(labelsize=5.2, length=1.5); cb.outline.set_linewidth(0.4)
    cb.set_label(label, fontsize=5.6)


def main():
    S.setup()
    s, ev = share_tables()
    fig, axs = plt.subplots(2, 3, figsize=(S.WIDTH, 4.7))
    plt.subplots_adjust(left=0.07, right=0.95, top=0.94, bottom=0.09, wspace=0.5, hspace=0.45)
    im = show(axs[0, 0], s, 'dD', DIAG_CMAP, norm=TwoSlopeNorm(0, -2.5, 2.5), contour=0.0,
              title='Diagnostic asymmetry $D^+-D^-$')
    cbar(fig, axs[0, 0], im, 'positive − negative (ln LR)')
    im = show(axs[0, 1], s, 'floor', SEQ, vmin=0, vmax=0.8, title='Floor of DISC assessments $u_{\\min}$')
    cbar(fig, axs[0, 1], im, '$u_{\\min}$')
    s['shift'] = s.sep_all - s.diag_all
    im = show(axs[0, 2], s, 'shift', LinearSegmentedColormap.from_list('sh', ['#f4f4f4', '#fbd2bd', S.TOL, '#a33a0c']),
              vmin=0, vmax=0.45, title='Shift by feedback (towards tolerance)')
    cbar(fig, axs[0, 2], im, 'self-consistent − fixed-input share')
    kw = dict(cmap=S.ALLOC_CMAP, vmin=0, vmax=1, contour=0.5)
    im = show(axs[1, 0], s, 'diag_all', title='Separation, identical environment', **kw)
    show(axs[1, 1], s, 'sep_all', title='Separation, self-consistent', **kw)
    if ev is not None and len(ev):
        show(axs[1, 2], ev, 'coop_35', title='Mean cooperation ($K=3,5$)', **kw)
    else:
        axs[1, 2].axis('off')
    cbar(fig, axs[1, 2], im, 'optimal share $k_1^*/K$', ticks=[0, 0.5, 1], ticklabels=['strict.', 'bal.', 'toler.'])
    for i in range(2):
        axs[i, 0].set_ylabel('$q$: refusal of a bad recipient approved')
    for ax, l in zip(axs.flat, 'abcdef'):
        S.panel_label(ax, l, x=-0.32, y=1.04)
    S.save(fig, os.path.join(FIG, 'R5_norm_plane'))
    print('saved R5')


if __name__ == '__main__':
    main()

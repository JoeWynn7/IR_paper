"""Figures for Supplementary Note 4.6. Run after analysis.py and run_validation.py.
Writes PDF and SVG files to ../figures/."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.lines import Line2D

import tcm

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
FIG = ROOT / 'figures'
FIG.mkdir(exist_ok=True)

# Categorical palette (validated with the dataviz validator: all six checks pass, light mode)
C_ALT = '#0077BB'      # alternating / anti-correlated mutants
C_OD = '#8C3D16'       # O-DISC
C_PERS = '#009988'     # persistent mutants
C_COMP = '#CC3311'     # complete observation
C_THETA = '#7B4FA0'    # finite observation probability
C_REF = '#53595E'      # neutral: independent mutant / sparse limit
GREEN, SECURE_FILL, INVASION_FILL = '#426D60', '#E4EEE8', '#EEDFDB'
GRID = '#D9D9D9'

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'axes.linewidth': .7,
                     'axes.labelsize': 8, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5,
                     'xtick.direction': 'out', 'ytick.direction': 'out', 'legend.fontsize': 7,
                     'pdf.fonttype': 42, 'svg.fonttype': 'none', 'lines.linewidth': 1.4})


def clean(ax):
    ax.spines[['top', 'right']].set_visible(False)
    ax.tick_params(length=3, width=.7, pad=2)


def letter(ax, s, x=-0.16, y=1.04):
    ax.text(x, y, s, transform=ax.transAxes, fontweight='bold', fontsize=10, va='bottom')


def save(fig, name):
    for ext in ('pdf', 'svg'):
        fig.savefig(FIG / f'{name}.{ext}', bbox_inches='tight', pad_inches=.03)
    plt.close(fig)


# ----------------------------------------------------------------------------
# Figure A: sparse observation and the sampled correlation
# ----------------------------------------------------------------------------
def figure_sampling():
    ts_ = pd.read_csv(DATA / 'analysis' / 'theta_scan.csv')
    th = np.r_[np.geomspace(1e-4, 0.5, 300), 1 - np.geomspace(0.5, 1e-4, 300)[1:]]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7), gridspec_kw=dict(width_ratios=[1, 1, 1]))
    ticks = [1e-4, 1e-2, 0.5, 0.99]
    tlab = [r'$10^{-4}$', '0.01', '0.5', '0.99']
    # a
    ax = axes[0]
    clean(ax)
    for lam, col, ls, lab in ((-1.0, C_ALT, '-', r'$-1$'), (-0.5, C_ALT, (0, (4, 2)), r'$-0.5$'),
                              (0.5, C_PERS, (0, (4, 2)), r'$0.5$'), (0.9, C_PERS, '-', r'$0.9$'),
                              (0.99, C_PERS, (0, (1, 1.2)), r'$0.99$')):
        y = tcm.lambda_theta(lam, th)
        ax.plot(th, y, color=col, ls=ls, lw=1.4)
    for lam, dy in ((-1.0, 0), (-0.5, 0), (0.5, 0), (0.9, -0.05), (0.99, 0.06)):
        ax.text(1.0007, float(tcm.lambda_theta(lam, 0.9995)) + dy, rf'$\lambda={lam:g}$', fontsize=6.2,
                ha='left', va='center', transform=ax.get_yaxis_transform(), clip_on=False)
    ax.axhline(0, color=C_REF, lw=.6)
    ax.set(xscale='logit', xlim=(1e-4, 0.9995), ylim=(-1.05, 1.05),
           xlabel=r'Observation probability, $\theta$', ylabel=r'Sampled correlation, $\tilde\lambda=\lambda_\theta$')
    ax.set_xticks(ticks); ax.set_xticklabels(tlab)
    ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    ax.axvline(0.01, color=GRID, lw=.8, ls=':')
    ax.text(0.011, -0.95, r'$\theta=1/100$', fontsize=6, color='#555555')
    letter(ax, 'a', x=-0.22)
    cases = (('SJ', 4, 3, 1.0, '-', r'SJ $(4,3)$, $\alpha=1$'),
             ('SJ', 4, 3, 0.8, (0, (4, 2)), r'SJ $(4,3)$, $\alpha=0.8$'),
             ('SC', 2, 0, 1.0, (0, (1, 1.2)), r'SC $(2,0)$, $\alpha=1$'))
    # b
    ax = axes[1]
    clean(ax)
    ax.axvspan(-1.02, 0, color='#F3F3F3', zorder=0, lw=0)
    ax.axhline(0, color='#777777', lw=.6)
    lams = np.linspace(-1, 0.999, 500)
    for nrm, k1, k2, alpha, ls, lab in cases:
        R = tcm.Resident(nrm, k1, k2, alpha, 1.0)
        L = R.r_R - 0.5 + 5 * (R.rho_batch(np.full(lams.size, 0.5), lams) - R.r_R)
        neg = lams <= 0
        ax.plot(lams[neg], L[neg], color=C_ALT, ls=ls, lw=1.4)
        ax.plot(lams[~neg], L[~neg], color=C_PERS, ls=ls, lw=1.4)
        od = R.odisc(0.5)[2]
        ax.plot([1.03, 1.11], [od, od], color=C_OD, lw=2, clip_on=False, solid_capstyle='butt')
    ax.text(1.03, 0.78, 'O-DISC\n' + r'$\delta=\frac{1}{2}$', fontsize=6.0, color=C_OD, va='top', clip_on=False)
    ax.text(-0.62, -2.75, 'dense\nobservation\nonly', fontsize=6.2, color='#444444', va='bottom')
    ax.text(0.04, 0.42, 'invades', fontsize=6.3, color='#946F68')
    ax.set(xlim=(-1.02, 1.0), ylim=(-4.1, 0.75), xlabel=r'Sampled correlation, $\tilde\lambda$ ($\chi=1/2$)',
           ylabel=r'Invasion payoff, $\Lambda_{\mathrm{X}}$')
    letter(ax, 'b', x=-0.22)
    # c
    ax = axes[2]
    clean(ax)
    ax.axhline(0, color='#777777', lw=.6)
    hs = []
    for nrm, k1, k2, alpha, ls, lab in cases:
        d = ts_[(ts_.norm == nrm) & (ts_.alpha == alpha) & (ts_.mutant == 'alternator')].sort_values('theta')
        d = d[d.theta < 0.9995]
        h, = ax.plot(d.theta, d.Lambda, color=C_ALT, ls=ls, lw=1.4)
        hs.append(h)
        ax.plot([1.6e-4], [d.Lambda_iid.iloc[0]], marker='<', ms=4, color=C_REF, clip_on=False, zorder=5)
    ax.set(xscale='logit', xlim=(1e-4, 0.9995), ylim=(-4.1, 0.75), xlabel=r'Observation probability, $\theta$',
           ylabel=r'Alternator payoff, $\Lambda_{\mathrm{X}}$')
    ax.set_xticks(ticks); ax.set_xticklabels(tlab)
    ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    ax.legend(hs, [c[-1] for c in cases], loc='lower left', frameon=False, fontsize=6.3, handlelength=2.4)
    letter(ax, 'c', x=-0.22)
    fig.tight_layout(w_pad=3.0)
    save(fig, 'SN46_Fig_sampling')


# ----------------------------------------------------------------------------
# Figure B: invasion landscapes and cost-neutral temporal effects
# ----------------------------------------------------------------------------
LAND_CMAP = LinearSegmentedColormap.from_list('land', ['#2F5D50', '#8FB3A5', '#F2F2F2', '#D9A191', '#A63A26'])


def figure_landscape():
    z = np.load(DATA / 'analysis' / 'landscapes.npz')
    chi, lam = z['chi'], z['lam']
    fig = plt.figure(figsize=(7.2, 3.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.05], wspace=0.45, bottom=0.27)
    for k, alpha in enumerate((1.0, 0.8)):
        ax = fig.add_subplot(gs[k])
        key = f'SJ_{alpha}'
        L = z[f'{key}_Lambda']
        rr = z[f'{key}_meta'][0]
        norm = TwoSlopeNorm(vmin=-4.5, vcenter=0.0, vmax=0.5)
        im = ax.pcolormesh(chi, lam, L.T, cmap=LAND_CMAP, norm=norm, shading='auto', rasterized=True)
        ax.contour(chi, lam, L.T, levels=[0], colors='k', linewidths=0.9)
        ax.plot(chi, tcm.lambda_min(chi), color='#222222', lw=0.8)
        ax.axhline(0, color=C_REF, lw=1.0, ls=(0, (4, 2)))
        ax.axvline(rr, color='#222222', lw=0.6, ls=':')
        ax.plot(0.5, -1.0, 'o', ms=5, mfc='white', mec=C_ALT, mew=1.4, clip_on=False, zorder=5)
        ax.plot(0.5 * rr, 0.0, 's', ms=4.5, mfc='white', mec=C_OD, mew=1.4, zorder=5)
        ax.set(xlim=(0, 1), ylim=(-1.02, 1.0), xlabel=r'Intended cooperation, $\chi$',
               ylabel=r'Sampled correlation, $\tilde\lambda$' if k == 0 else None)
        ax.set_title(rf'SJ $(4,3)$, $\alpha={alpha:g}$', fontsize=8, pad=3)
        ax.text(0.03, 0.07, 'sparse limit', fontsize=6.3, color='#333333', va='bottom')
        ax.text(0.02, -0.55, 'requires\ndense\nobservation', fontsize=6.3, color='#333333')
        ax.text(0.56, 0.82, 'persistent', fontsize=6.3, color='#333333')
        clean(ax)
        letter(ax, 'ab'[k], x=-0.2)
    pa, pb = fig.axes[0].get_position(), fig.axes[-1].get_position()
    cax = fig.add_axes([pa.x0 + 0.25 * (pb.x1 - pa.x0), 0.075, 0.5 * (pb.x1 - pa.x0), 0.022])
    cb = fig.colorbar(im, cax=cax, orientation='horizontal', ticks=[-4, -2, 0, 0.5])
    cb.ax.tick_params(labelsize=6, length=2, pad=1)
    cb.set_label(r'Invasion payoff $\Lambda_{\mathrm{X}}$ ($b/c=5$)', fontsize=6.8, labelpad=1)
    cb.outline.set_linewidth(.5)

    ax = fig.add_subplot(gs[2])
    clean(ax)
    R = tcm.Resident('SJ', 4, 3, 0.8, 1.0)
    ax.axhline(0, color='#777777', lw=.6)
    ax.axvline(0, color='#777777', lw=.5, ls=':')
    hs = []
    for d_, ls in ((0.0, '-'), (0.005, (0, (4, 2))), (0.02, (0, (1, 1.2)))):
        chi = R.r_R * (1 - d_)
        lm = float(tcm.lambda_min(chi))
        ls_ = np.linspace(lm, 0.1, 200)
        L = R.r_R - chi + 5 * (R.rho_batch(np.full(ls_.size, chi), ls_) - R.r_R)
        h, = ax.plot(ls_, L * 1e4, color='#222222', ls=ls, lw=1.2)
        hs.append(h)
        ax.plot(lm, L[0] * 1e4, 'o', ms=3.5, color=C_COMP, zorder=5)
    hs.append(Line2D([], [], ls='', marker='o', ms=3.5, color=C_COMP))
    ax.legend(hs, [r'$\chi=r^*_{\mathrm{R}}$', r'$\chi=0.995\,r^*_{\mathrm{R}}$', r'$\chi=0.98\,r^*_{\mathrm{R}}$',
                   r'$\tilde\lambda=\lambda_{\min}(\chi)$'], loc='upper right', frameon=False, fontsize=6.2, handlelength=2.2)
    ax.set(xlim=(-0.05, 0.1), ylim=(-16, 3), xlabel=r'Sampled correlation, $\tilde\lambda$',
           ylabel=r'$\Lambda_{\mathrm{X}}$ ($\times10^{-4}$)')
    ax.set_title(r'Near the resident, SJ $(4,3)$, $\alpha=0.8$', fontsize=8, pad=3)
    letter(ax, 'c', x=-0.24)
    save(fig, 'SN46_Fig_landscape')


# ----------------------------------------------------------------------------
# Figure C: security by regime across norms
# ----------------------------------------------------------------------------
def figure_security():
    df = pd.read_csv(DATA / 'analysis' / 'security_by_regime.csv')
    fig, axes = plt.subplots(2, 4, figsize=(7.2, 3.9), sharex=True)
    for j, nrm in enumerate(('SC', 'SH', 'SJ', 'SS')):
        k1, k2 = tcm.SELECTED_DEPTHS[nrm]
        d = df[(df.norm == nrm) & (df.k1 == k1) & (df.k2 == k2)].sort_values('alpha')
        hi = d
        low = d[d.r_R < 0.9]
        ax = axes[0, j]
        clean(ax)
        sec = hi[hi.Hinf_iid >= 0.2]
        if len(sec):
            ax.axvspan(sec.alpha.min(), sec.alpha.max(), color=SECURE_FILL, zorder=0, lw=0)
        if len(low):
            for axx in (axes[0, j], axes[1, j]):
                axx.axvspan(low.alpha.min(), low.alpha.max() + 0.005, ymin=0, ymax=0.035, color='#BBBBBB', lw=0, zorder=1)
        hp = hi.Hinf_persistent.replace(-np.inf, np.nan)
        ax.plot(hi.alpha, hi.Hinf_iid, color=C_REF, lw=1.6, label='Independent (= O-DISC family)')
        ax.plot(hi.alpha, hp, color=C_PERS, lw=1.2, ls=(0, (4, 2)), label=r'Persistent class, $\tilde\lambda\in[0,1)$')
        bad = hi[~np.isfinite(hi.Hinf_persistent)]
        if len(bad):
            ax.plot(bad.alpha, np.full(len(bad), 0.07), 'v', color=C_PERS, ms=3.2, clip_on=False, zorder=6)
        ax.axhline(0.2, color='#777777', lw=.7, ls=':')
        ax.set(ylim=(0, 1.0), xlim=(0, 1))
        ax.set_title(f'{nrm} $({k1},{k2})$', fontsize=8, pad=3)
        if j == 0:
            ax.set_ylabel(r'$\inf H$ (reputation lost per unit' + '\n' + r'of withheld cooperation)')
            ax.text(0.02, 0.215, r'$c/b=0.2$', fontsize=6.3, color='#555555', va='bottom')
        letter(ax, 'abcd'[j], x=-0.3 if j == 0 else -0.2)

        ax = axes[1, j]
        clean(ax)
        if len(sec):
            ax.axvspan(sec.alpha.min(), sec.alpha.max(), color=SECURE_FILL, zorder=0, lw=0)
        for col, c, ls, lab in (('Lmax_iid', C_REF, '-', 'Independent'),
                                ('Lmax_complete', C_COMP, '-', r'Complete observation ($\theta=1$)'),
                                ('Lmax_theta0.01', C_THETA, (0, (4, 2)), r'$\theta=0.01$'),
                                ('Lmax_theta0.001', C_THETA, (0, (1, 1.2)), r'$\theta=0.001$')):
            y = hi[col].where(hi[col] > 1e-10)
            ax.plot(hi.alpha, y, color=c, ls=ls, lw=1.3 if c != C_REF else 1.6, label=lab)
        ax.set(yscale='log', ylim=(1e-8, 1), xlim=(0, 1), xlabel=r'Tolerance strength, $\alpha$')
        if j == 0:
            ax.set_ylabel(r'Largest invasion payoff,' + '\n' + r'$\max\Lambda_{\mathrm{X}}$ ($\chi\leq r^*_{\mathrm{R}}$, $b/c=5$)')
    h1 = [Line2D([], [], color=C_REF, lw=1.6), Line2D([], [], color=C_PERS, lw=1.2, ls=(0, (4, 2))),
          Line2D([], [], color=C_COMP, lw=1.3), Line2D([], [], color=C_THETA, lw=1.3, ls=(0, (4, 2))),
          Line2D([], [], color=C_THETA, lw=1.3, ls=(0, (1, 1.2))),
          mpl.patches.Patch(color=SECURE_FILL), mpl.patches.Patch(color='#BBBBBB'),
          Line2D([], [], ls='', marker='v', color=C_PERS, ms=3.2)]
    fig.legend(h1, ['Independent mutants (O-DISC family)', r'Persistent class, $\tilde\lambda\in[0,1)$',
                    r'Complete observation, $\theta=1$', r'$\theta=0.01$', r'$\theta=0.001$',
                    'Secure against O-DISC (Table S5)', r'Selected root $r^*_{\mathrm{R}}<0.9$',
                    r'Persistent mutants invade for every $b/c$'],
               loc='lower center', ncol=3, frameon=False, fontsize=6.8, bbox_to_anchor=(0.5, -0.04))
    fig.tight_layout(rect=(0, 0.09, 1, 1), w_pad=0.8, h_pad=0.8)
    save(fig, 'SN46_Fig_security')


# ----------------------------------------------------------------------------
# Figure D: individual-based validation
# ----------------------------------------------------------------------------
def load_runs():
    frames = []
    for name in ('V1', 'V2', 'V3', 'V3b', 'V4', 'V5', 'V6', 'V7'):
        f = DATA / 'simulation' / f'{name}_runs.csv'
        if f.exists():
            frames.append(pd.read_csv(f))
    df = pd.concat(frames, ignore_index=True)
    df = df[df.set != 'V3short']
    od = df.kind == 'odisc'
    # O-DISC: use its measured intended cooperation in the payoff prediction
    df.loc[od, 'Lambda_EMP'] = (df.r_R_sim - df.chi_measured + 5.0 * (df.rho_EMP - df.r_R_sim))[od]
    return df


def classify(row):
    if row.kind == 'odisc':
        return 'odisc'
    if row.lam_t < -1e-12:
        return 'anti'
    if row.lam_t > 1e-12:
        return 'pers'
    return 'iid'


def figure_validation():
    df = load_runs()
    df['cls'] = df.apply(classify, axis=1)
    g = df.groupby(['set', 'norm', 'alpha', 'mode', 'theta', 'label']).agg(
        r_X=('r_X', 'mean'), r_se=('r_X', lambda x: x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan),
        rho=('rho_EMP', 'mean'), L_dir=('Lambda_direct', 'mean'),
        L_se=('Lambda_direct', lambda x: x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else np.nan),
        L_emp=('Lambda_EMP', 'mean'), cls=('cls', 'first'), n=('rep', 'size')).reset_index()
    # V3long: batches of 5 updates are shorter than the autocorrelation time; use 20000-update windows
    z3 = np.load(DATA / 'simulation' / 'V3_series.npz')
    ser = np.vstack([z3['V3long_0'], z3['V3long_1']])
    w = ser[:, :20000].reshape(ser.shape[0], 5, 4000).mean(axis=2).ravel()
    g.loc[g.set == 'V3long', 'r_se'] = w.std(ddof=1) / np.sqrt(w.size)
    # pooled batch standard error where replicate standard errors rest on few runs
    bse = df.groupby(['set', 'norm', 'alpha', 'mode', 'theta', 'label']).r_X_batch_se.apply(
        lambda x: np.sqrt((x**2).sum()) / len(x)).reset_index(drop=True)
    g['r_se_batch'] = bse.values
    g.loc[g.set == 'V3long', 'r_se_batch'] = g.loc[g.set == 'V3long', 'r_se']
    g['diff'] = g.r_X - g.rho
    g['z'] = g['diff'] / np.maximum(g.r_se.fillna(0), g.r_se_batch)
    g.to_csv(DATA / 'simulation' / 'validation_summary.csv', index=False)
    colors = dict(anti=C_ALT, iid=C_REF, pers=C_PERS, odisc=C_OD)
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6))
    for k, (ax, x, y, ye, lim) in enumerate(((axes[0, 0], 'rho', 'r_X', 'r_se', (0, 1.02)),
                                             (axes[0, 1], 'L_emp', 'L_dir', 'L_se', (-4.3, 0.6)))):
        clean(ax)
        ax.plot(lim, lim, color='#999999', lw=.7, zorder=0)
        for c in ('iid', 'odisc', 'pers', 'anti'):
            for mode, mk in ((0, 'o'), (1, '^')):
                s = g[(g.cls == c) & (g['mode'] == mode)]
                if len(s):
                    ax.errorbar(s[x], s[y], yerr=2 * (np.maximum(s[ye].fillna(0), s.r_se_batch) if k == 0 else s[ye].fillna(0)), fmt=mk, ms=4.2, mfc='white', mec=colors[c],
                                mew=1.1, ecolor=colors[c], elinewidth=.8, capsize=0, zorder=3)
        ax.set(xlim=lim, ylim=lim)
        if k == 0:
            ax.set(xlabel=r'Predicted reputation (augmented chain)', ylabel=r'Simulated reputation, $r^*_{\mathrm{X}}$')
            err = (g.r_X - g.rho)
            ax.text(0.03, 0.93, f'max |difference| = {err.abs().max():.4f}\nmedian = {err.abs().median():.4f}',
                    transform=ax.transAxes, fontsize=6.5, va='top')
        else:
            ax.set(xlabel=r'Predicted invasion payoff, $\Lambda_{\mathrm{X}}$',
                   ylabel=r'Simulated payoff (realized donations)')
            ax.axhline(0, color='#cccccc', lw=.6, zorder=0)
            ax.axvline(0, color='#cccccc', lw=.6, zorder=0)
        letter(ax, 'ab'[k])
    hand = [Line2D([], [], ls='', marker='o', mfc='white', mec=colors[c], mew=1.1, ms=4.5) for c in ('anti', 'iid', 'odisc', 'pers')]
    hand += [Line2D([], [], ls='', marker='o', color='k', mfc='k', ms=3.5),
             Line2D([], [], ls='', marker='^', color='k', mfc='k', ms=3.5)]
    axes[0, 1].legend(hand, ['Alternating / anti-correlated', 'Independent', 'O-DISC', 'Persistent',
                             'Original model (solitary)', r'Reference model ($\theta$ fixed)'],
                      loc='lower right', frameon=False, fontsize=6.3, handletextpad=0.3)

    # c: washing out in the original model (V1)
    ax = axes[1, 0]
    clean(ax)
    v1 = pd.read_csv(DATA / 'simulation' / 'V1_runs.csv')
    for alpha, mk, ls in ((1.0, 'o', '-'), (0.8, 's', (0, (4, 2)))):
        d = v1[v1.alpha == alpha]
        rows = []
        for n, dd in d.groupby('n_keep'):
            a = dd[dd.label == 'alternator'].sort_values('rep').r_X.values
            i = dd[dd.label == 'iid_chi0.5'].sort_values('rep').r_X.values
            diff = a - i
            rows.append((1 / n, diff.mean(), diff.std(ddof=1) / np.sqrt(diff.size)))
        rows = np.array(rows)
        ax.errorbar(rows[:, 0], rows[:, 1] * 1e3, yerr=2 * rows[:, 2] * 1e3, fmt=mk, ms=4.5, mfc='white',
                    mec=C_ALT, mew=1.1, ecolor=C_ALT, elinewidth=.8, capsize=0, zorder=3,
                    label=rf'simulation, $\alpha={alpha:g}$')
        R = tcm.Resident('SJ', 4, 3, alpha, 1.0)
        th = np.geomspace(2e-3, 0.06, 80)
        pred = R.rho_batch(np.full(th.size, 0.5), tcm.lambda_theta(-1.0, th)) - R.rho_iid(0.5)
        ax.plot(th, pred * 1e3, color=C_ALT, ls=ls, lw=1.2, label=rf'theory, $\alpha={alpha:g}$')
    ax.axhline(0, color='#777777', lw=.7)
    ax.set_xscale('log')
    ax.set_xticks([1 / 200, 1 / 100, 1 / 50, 1 / 25]); ax.set_xticklabels(['1/200', '1/100', '1/50', '1/25'])
    ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
    ax.set(xlim=(3.5e-3, 0.05), ylim=(-1, 4), xlabel=r'$\theta=1/n_{\mathrm{obs}}$ (original model)',
           ylabel=r'$r^*_{\mathrm{X}}$(alternator) $-$ $r^*_{\mathrm{X}}$(independent)' + '\n' + r'($\times10^{-3}$)')
    ax.legend(frameon=False, fontsize=6.3, loc='upper left', ncol=2, columnspacing=1.0)
    ax.set_title(r'SJ $(4,3)$; $n_{\mathrm{obs}}=27$–$202$ observers', fontsize=8, pad=3)
    letter(ax, 'c')

    # d: persistence pitfall (V3)
    ax = axes[1, 1]
    clean(ax)
    z = np.load(DATA / 'simulation' / 'V3_series.npz')
    bu = int(z['batch_updates'][0])
    series = np.vstack([z['V3long_0'], z['V3long_1']])     # 4 mutants x batches
    long_mean = series.mean()
    R = tcm.Resident('SJ', 4, 3, 0.8, 1.0)
    v3 = pd.read_csv(DATA / 'simulation' / 'V3_runs.csv')
    lv = v3[v3.set == 'V3long']
    pred_emp = lv.rho_EMP.mean()
    windows = (1, 4, 40, 400, 4000)
    rng = np.random.default_rng(1)
    for w in windows:
        n = series.shape[1] // w
        m = series[:, :n * w].reshape(series.shape[0], n, w).mean(axis=2).ravel()
        if m.size > 400:
            m = rng.choice(m, 400, replace=False)
        xw = w * bu * np.exp(rng.normal(0, 0.06, m.size))
        ax.plot(xw, m, '.', ms=2.2, color=C_PERS, alpha=0.45, rasterized=True)
        lo, hi = np.percentile(m, [5, 95])
        ax.plot([w * bu] * 2, [lo, hi], color='#222222', lw=1.4, solid_capstyle='butt')
    sh = v3[v3.set == 'V3short']
    for init, col, off in ((0, C_COMP, 0.82), (1, C_ALT, 1.22)):
        s = sh[sh.rep % 2 == init]
        ax.plot(np.full(len(s), 40 * off), s.r_X, 'x', ms=3.2, color=col, mew=.9)
    ax.axhline(long_mean, color='#222222', lw=.8)
    ax.axhline(pred_emp, color=C_PERS, lw=.8, ls=(0, (4, 2)))
    ax.set(xscale='log', ylim=(-0.03, 1.03), xlim=(2.5, 4e5), xlabel='Averaging window (record updates per observer)',
           ylabel=r'Estimate of $r^*_{\mathrm{X}}$')
    ax.set_title(r'Persistent mutant, $\tilde\lambda=0.95$ ($\zeta=20$), $\alpha=0.8$', fontsize=8, pad=3)
    ax.text(1.2e3, 0.97, 'short runs (40 updates):\n' + r'$\times$ started in D (red), in C (blue)', fontsize=6.0, va='top')
    ax.text(3.2e5, long_mean + 0.03, 'long-run', fontsize=6, ha='right')
    letter(ax, 'd')
    fig.tight_layout(w_pad=2.0, h_pad=1.6)
    save(fig, 'SN46_Fig_validation')


if __name__ == '__main__':
    figure_sampling()
    figure_landscape()
    figure_validation()
    if (DATA / 'analysis' / 'security_by_regime.csv').exists():
        figure_security()

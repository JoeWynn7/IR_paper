"""Generate LaTeX table bodies and a numbers file for SN 4.6 from the saved data.
Run after analysis.py and run_validation.py; writes ../latex/tables/*.tex and ../data/key_numbers.json."""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

import tcm

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / 'data' / 'analysis'
SIM = ROOT / 'data' / 'simulation'
OUT = ROOT / 'latex' / 'tables'
OUT.mkdir(parents=True, exist_ok=True)


def f(x, d=4):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return '--'
    return f'{x:.{d}f}'.replace('-', '$-$')


def sci(x):
    if x <= 0:
        return '0'
    e = int(np.floor(np.log10(x)))
    m = round(x / 10**e, 1)
    if m >= 10:
        m, e = m / 10, e + 1
    return f'${m:.1f}\\times10^{{{e}}}$'


numbers = {}

# --- Table: Christian's comparison (SJ (4,3)) ---------------------------------
cc = pd.read_csv(A / 'christian_comparison.csv')
sj = cc[cc.norm == 'SJ']
order = [('O-DISC delta=0.5', 'any', r'O-DISC, $\delta=\tfrac12$', r'any $\theta$'),
         ('iid unconditional', 'any', r'Independent, $\chi=\tfrac12$', r'any $\theta$'),
         ('alternator', 'theta -> 0', r'Alternator', r'$\theta\to0$'),
         ('alternator', '100 observers', r'Alternator', r'$\theta=1/100$'),
         ('alternator', '25 observers', r'Alternator', r'$\theta=1/25$'),
         ('alternator', 'complete observation', r'Alternator', r'$\theta=1$ (reference)'),
         ('persistent chi=0.5, lam_t=0.5', 'any', r'Persistent, $\tilde\lambda=0.5$', r'scaled'),
         ('persistent chi=0.5, lam_t=0.9', 'any', r'Persistent, $\tilde\lambda=0.9$', r'scaled'),
         ('persistent chi=0.5, lam_t -> 1', 'any', r'Persistent, $\tilde\lambda\to1$', r'scaled')]
lines = []
for key, obs, name, obsname in order:
    cells = [name, obsname]
    for alpha in (1.0, 0.8):
        d = sj[(sj.alpha == alpha) & sj.mutant.str.startswith(key) & sj.observation.str.contains(obs.split()[0] if obs != 'any' else '')]
        if key == 'alternator':
            d = d[d.observation.str.contains({'theta -> 0': 'infinity', '100 observers': '100 observers',
                                              '25 observers': '25 observers', 'complete observation': 'complete'}[obs])]
        r = d.iloc[0]
        cells += [f(r.chi, 4), f(r.lam_t, 4) if abs(r.lam_t) > 0 else '0', f(r.r_X, 4), f(r.Lambda, 3), f(r.bc_star, 3)]
    lines.append(' & '.join(cells) + r' \\')
(OUT / 'christian_rows.tex').write_text('\n'.join(lines) + '\n')
for alpha in (1.0, 0.8):
    d = sj[sj.alpha == alpha]
    numbers[f'SJ43_alpha{alpha}'] = dict(r_R=float(d.r_R.iloc[0]),
                                         rows=d[['mutant', 'observation', 'chi', 'lam_t', 'r_X', 'Lambda', 'bc_star']].to_dict('records'))

# --- Table: cross-norm summary --------------------------------------------------
sm = pd.read_csv(A / 'summary_table_norms.csv')
lines = []
for _, r in sm.iterrows():
    if r.r_R < 0.9:
        lines.append(f"{r.norm} & $({r.k1},{r.k2})$ & {r.alpha:g} & \\multicolumn{{7}}{{l}}{{high-reputation root lost ($r^*_{{\\mathrm R}}={r.r_R:.3f}$)}} \\\\")
        continue
    lines.append(' & '.join([r.norm, f'$({r.k1},{r.k2})$', f'{r.alpha:g}', f(r.r_R, 4), f(r.L_odisc05, 3),
                             f(r.L_alt_sparse, 3), f(r.L_alt_complete, 3), sci(r.Lmax_persistent) if r.Lmax_persistent > 1e-10 else '0',
                             sci(r.Lmax_theta001), sci(r.Lmax_complete)]) + r' \\')
(OUT / 'norms_rows.tex').write_text('\n'.join(lines) + '\n')

# --- Security intervals by regime ------------------------------------------------
sec = pd.read_csv(A / 'security_by_regime.csv')
comp = json.loads((A / 'complete_observation_secure_alphas.json').read_text())
lines = []
paper = {'SC': r'$[0,\,0.807064]$', 'SH': r'$(0.591161,\,0.806464]$', 'SJ': r'$(0.566986,\,0.803604]$', 'SS': r'$[0,\,1]$'}


def gap(alpha):
    R = tcm.Resident('SS', 1, 2, alpha, 1.0)
    return R.r_R - (R.r_R * R.R(R.Phi_C) + (1 - R.r_R) * R.R(R.Phi_D))


alpha_g = brentq(gap, 0.1, 0.25, xtol=1e-12)
numbers['SS12_chord_alpha'] = alpha_g
numbers['SS12_chord_rR'] = tcm.Resident('SS', 1, 2, alpha_g, 1.0).r_R
for norm in ('SC', 'SH', 'SJ', 'SS'):
    k1, k2 = tcm.SELECTED_DEPTHS[norm]
    d = sec[(sec.norm == norm) & (sec.k1 == k1) & (sec.k2 == k2)]
    si = set(d[d.Hinf_iid >= 0.2].alpha)
    sp = set(d[d.Hinf_persistent >= 0.2].alpha)
    same = si == sp
    pers = 'as O-DISC' if same else (r'$[%.6f,\,1]$' % alpha_g if norm == 'SS' else 'differs')
    co = 'none' if not comp[norm] else ('$\\{0\\}$' if comp[norm] == [0.0] else str(comp[norm]))
    hi = d[(d.alpha == 0.8)]
    lines.append(' & '.join([norm, f'$({k1},{k2})$', paper[norm], pers, co,
                             sci(float(hi['Lmax_theta0.001'].iloc[0])), sci(float(hi['Lmax_theta0.01'].iloc[0])),
                             sci(float(hi.Lmax_complete.iloc[0]))]) + r' \\')
    numbers[f'security_{norm}'] = dict(iid_points=len(si), persistent_points=len(sp), identical=same,
                                       complete_secure=comp[norm],
                                       drho_dlam_alpha08=float(hi.drho_dlam_at_rR.iloc[0]))
(OUT / 'security_rows.tex').write_text('\n'.join(lines) + '\n')

# --- Implication bands and depth scan -------------------------------------------
b = pd.read_csv(A / 'implication_bands.csv')
for (norm, k1, k2, alpha) in (('SJ', 4, 3, 1.0), ('SJ', 4, 3, 0.8), ('SC', 2, 0, 1.0), ('SC', 2, 0, 0.8),
                               ('SH', 3, 0, 0.8), ('SS', 1, 2, 0.8)):
    r = b[(b.norm == norm) & (b.k1 == k1) & (b.k2 == k2) & (np.isclose(b.alpha, alpha))].iloc[0]
    numbers[f'band_{norm}{k1}{k2}_alpha{alpha}'] = dict(odisc=r.bc_star_odisc05, alt_sparse=r.bc_star_alt_sparse,
                                                       alt_complete=r.bc_star_alt_complete)
ds = pd.read_csv(A / 'depth_scan_SJ.csv')
ds = ds[ds.high_root]
numbers['depth_alt_complete_positive_alpha1'] = [(int(r.k1), int(r.k2), round(r.Lambda_alt_complete, 3))
                                                 for _, r in ds[(ds.alpha == 1.0) & (ds.Lambda_alt_complete > 0)].iterrows()]
numbers['depth_alt_complete_positive_alpha08'] = [(int(r.k1), int(r.k2)) for _, r in
                                                  ds[(ds.alpha == 0.8) & (ds.Lambda_alt_complete > 0)].iterrows()]
numbers['depth_scan_highroot_count'] = dict(alpha1=int((ds.alpha == 1.0).sum()), alpha08=int((ds.alpha == 0.8).sum()))
lines = []
for k1 in range(1, 6):
    cells = [f'{k1}']
    for alpha in (1.0, 0.8):
        for k2 in range(0, 6):
            r = ds[(ds.k1 == k1) & (ds.k2 == k2) & (ds.alpha == alpha)]
            cells.append(f(float(r.Lambda_alt_complete.iloc[0]), 2) if len(r) else '--')
    lines.append(' & '.join(cells) + r' \\')
(OUT / 'depth_rows.tex').write_text('\n'.join(lines) + '\n')

# --- theta scan facts --------------------------------------------------------------
ts = pd.read_csv(A / 'theta_scan.csv')
for norm, alpha in (('SJ', 1.0), ('SJ', 0.8), ('SC', 1.0)):
    d = ts[(ts.norm == norm) & (ts.alpha == alpha) & (ts.mutant == 'alternator')].sort_values('theta')
    j = d.Lambda.idxmax()
    entry = dict(max_Lambda=float(d.Lambda.max()), theta_at_max=float(d.loc[j, 'theta']),
                 Lambda_iid=float(d.Lambda_iid.iloc[0]), Lambda_odisc05=float(d.Lambda_odisc05.iloc[0]))
    s = np.sign(d.Lambda.values)
    if (s > 0).any():
        k = np.flatnonzero(np.diff(s) != 0)[0]
        entry['theta_zero_crossing'] = float(np.interp(0, d.Lambda.values[k:k + 2], d.theta.values[k:k + 2]))
    R = tcm.Resident(norm, *tcm.SELECTED_DEPTHS[norm], alpha, 1.0)
    h = 1e-6
    entry['first_order_coeff'] = 5 * (-0.5) * (R.rho(0.5, h) - R.rho(0.5, -h)) / (2 * h)
    numbers[f'alternator_theta_{norm}_alpha{alpha}'] = entry

# --- validation facts ------------------------------------------------------------------
g = pd.read_csv(SIM / 'validation_summary.csv')
numbers['validation'] = dict(groups=int(len(g)), max_abs_diff=float(g['diff'].abs().max()),
                             median_abs_diff=float(g['diff'].abs().median()),
                             frac_z2=float((g.z.abs() < 2).mean()), frac_z3=float((g.z.abs() < 3).mean()),
                             payoff_max_abs=float((g.L_dir - g.L_emp).abs().max()),
                             payoff_median_abs=float((g.L_dir - g.L_emp).abs().median()))
runs = {n: pd.read_csv(SIM / f'{n}_runs.csv') for n in ('V1', 'V2', 'V3', 'V3b', 'V4', 'V5', 'V6', 'V7')}
v2 = runs['V2']
r = v2[(v2.alpha == 1.0) & (v2.label == 'zeta4.0_chi0.9')]
numbers['V2_example'] = dict(r_X=float(r.r_X.mean()), se=float(r.r_X.std(ddof=1) / np.sqrt(len(r))),
                             rho_EMP=float(r.rho_EMP.mean()), rho_MF=float(r.rho_MF.mean()), rho_iid=float(r.rho_iid_MF.mean()),
                             L_sim=float(r.Lambda_sim.mean()), L_iid=float(tcm.Resident('SJ', 4, 3, 1.0, 1.0).payoff(0.9, r.rho_iid_MF.mean())))
v7 = runs['V7']
gain = v7[v7.label.str.startswith('zeta')].sort_values('rep').r_X.values - v7[v7.label.str.startswith('iid')].sort_values('rep').r_X.values
gain_p = v7[v7.label.str.startswith('zeta')].sort_values('rep').rho_EMP.values - v7[v7.label.str.startswith('iid')].sort_values('rep').rho_EMP.values
numbers['V7'] = dict(chi=float(v7.chi_nominal.iloc[0]), r_R_sim=float(v7.r_R_sim.mean()), gain=float(gain.mean()),
                     gain_se=float(gain.std(ddof=1) / np.sqrt(gain.size)), gain_pred=float(gain_p.mean()))
v3 = runs['V3']
sh = v3[v3.set == 'V3short']
numbers['V3'] = dict(long=v3[v3.set == 'V3long'][['r_X', 'rho_EMP', 'rho_MF']].mean().to_dict(),
                     short_start_D=float(sh[sh.rep % 2 == 0].r_X.mean()), short_start_C=float(sh[sh.rep % 2 == 1].r_X.mean()),
                     short_extreme_frac=float(((sh.r_X < 0.1) | (sh.r_X > 0.9)).mean()))
v3b = runs['V3b']
numbers['V3b'] = dict(diffs=(v3b.r_X - v3b.rho_EMP).tolist(), mean=float((v3b.r_X - v3b.rho_EMP).mean()),
                      sd=float((v3b.r_X - v3b.rho_EMP).std(ddof=1)))
v1 = runs['V1']
numbers['V1_resident'] = v1.groupby(['alpha', 'n_res']).r_R_sim.mean().reset_index().to_dict('records')
v5 = runs['V5']
numbers['V5'] = v5.groupby(['mode', 'theta', 'label'])[['Lambda_sim', 'Lambda_MF']].mean().reset_index().to_dict('records')
(ROOT / 'data' / 'key_numbers.json').write_text(json.dumps(numbers, indent=1, default=float))
print(json.dumps({k: v for k, v in numbers.items() if not k.startswith('SJ43')}, indent=1, default=float)[:6000])

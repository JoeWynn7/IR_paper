"""Numerical analysis for Supplementary Note 4.6. Run: python analysis.py
Writes CSV/NPZ files to ../data/analysis/."""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq

import security as S
import tcm

OUT = Path(__file__).resolve().parents[1] / 'data' / 'analysis'
OUT.mkdir(parents=True, exist_ok=True)
BC = 5.0
NORMS = ('SC', 'SH', 'SJ', 'SS')


def bc_star(r_r, chi, r_x):
    """Benefit-to-cost ratio above which the mutant is excluded (inf if never)."""
    if r_x >= r_r:
        return np.inf
    return (r_r - chi) / (r_r - r_x)


# ----------------------------------------------------------------------------
# 1. Christian's comparison
# ----------------------------------------------------------------------------
def christian_rows(norm, k1, k2, alpha, bc=BC):
    R = tcm.Resident(norm, k1, k2, alpha, 1.0, bc=bc)
    rr = R.r_R
    chi_od = 0.5 * rr
    d_eq = 1 - 0.5 / rr
    rows = []

    def add(name, model, chi, lam, theta, lam_t, r_x):
        rows.append(dict(norm=norm, k1=k1, k2=k2, alpha=alpha, b_over_c=bc, r_R=rr,
                         mutant=name, observation=model, chi=chi, lam=lam, theta=theta, lam_t=lam_t,
                         r_X=r_x, cost_saved=rr - chi, reputation_term=bc * (r_x - rr),
                         Lambda=R.payoff(chi, r_x, bc), bc_star=bc_star(rr, chi, r_x)))

    add('O-DISC delta=0.5', 'any', chi_od, 0.0, np.nan, 0.0, R.rho_iid(chi_od))
    add(f'iid unconditional chi=0.5 (= O-DISC delta_eq={d_eq:.7f})', 'any', 0.5, 0.0, np.nan, 0.0, R.rho_iid(0.5))
    add('alternator', 'solitary, N -> infinity (theta -> 0)', 0.5, -1.0, 0.0, 0.0, R.rho_iid(0.5))
    for n in (25, 100):
        th = 1.0 / n
        lt = float(tcm.lambda_theta(-1.0, th))
        add('alternator', f'solitary, {n} observers (theta=1/{n})', 0.5, -1.0, th, lt, R.rho(0.5, lt))
    add('alternator', 'complete observation (theta=1, reference model)', 0.5, -1.0, 1.0, -1.0, R.rho(0.5, -1.0))
    lm = float(tcm.lambda_min(chi_od))
    add('maximally anti-correlated, chi = r_R/2', 'complete observation (theta=1, reference model)',
        chi_od, lm, 1.0, lm, R.rho(chi_od, lm))
    for lt in (0.5, 0.9):
        add(f'persistent chi=0.5, lam_t={lt}', 'any theta, persistence scaled with N', 0.5, np.nan, np.nan, lt, R.rho(0.5, lt))
    add('persistent chi=0.5, lam_t -> 1', 'any theta, persistence scaled with N', 0.5, 1.0, np.nan, 1.0,
        tcm.chord_reputation(0.5, R.Phi_C, R.Phi_D, k1, k2, alpha, 1.0))
    return rows


def christian():
    rows = []
    for norm in NORMS:
        k1, k2 = tcm.SELECTED_DEPTHS[norm]
        for alpha in (1.0, 0.8):
            rows += christian_rows(norm, k1, k2, alpha)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'christian_comparison.csv', index=False)
    return df


def implication_bands():
    """b/c ranges in which O-DISC(0.5) is excluded but the alternator is not."""
    rows = []
    for norm in NORMS:
        for dep in ((1, 1), tcm.SELECTED_DEPTHS[norm]):
            k1, k2 = dep
            for alpha in np.round(np.linspace(0, 1, 101), 4):
                st = tcm.resident_state(norm, k1, k2, alpha, 1.0)
                if st is None:
                    continue
                R = tcm.Resident(norm, k1, k2, alpha, 1.0)
                rr = R.r_R
                if rr < 0.5:
                    continue
                od = bc_star(rr, 0.5 * rr, R.rho_iid(0.5 * rr))
                alt0 = bc_star(rr, 0.5, R.rho_iid(0.5))
                alt1 = bc_star(rr, 0.5, R.rho(0.5, -1.0))
                rows.append(dict(norm=norm, k1=k1, k2=k2, alpha=alpha, r_R=rr,
                                 bc_star_odisc05=od, bc_star_alt_sparse=alt0, bc_star_alt_complete=alt1,
                                 fail_band_sparse=(od, alt0) if alt0 > od else None,
                                 fail_band_complete=(od, alt1) if alt1 > od else None,
                                 width_sparse=max(alt0 - od, 0.0) if np.isfinite(alt0) else np.inf,
                                 width_complete=max(alt1 - od, 0.0) if np.isfinite(alt1) else np.inf))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'implication_bands.csv', index=False)
    return df


# ----------------------------------------------------------------------------
# 2. Alternator and correlated mutants as a function of theta
# ----------------------------------------------------------------------------
def theta_scan():
    thetas = np.unique(np.r_[np.geomspace(1e-4, 1.0, 241), 1 / 25, 1 / 50, 1 / 100, 1 / 200])
    rows = []
    for norm in NORMS:
        k1, k2 = tcm.SELECTED_DEPTHS[norm]
        for alpha in (1.0, 0.8):
            R = tcm.Resident(norm, k1, k2, alpha, 1.0)
            for label, chi, lam in (('alternator', 0.5, -1.0), ('persistent_lam0.9', 0.5, 0.9),
                                    ('persistent_lam0.99', 0.5, 0.99)):
                lts = tcm.lambda_theta(lam, thetas)
                rho = R.rho_batch(np.full(thetas.size, chi), lts)
                for th, lt, r in zip(thetas, lts, rho):
                    rows.append(dict(norm=norm, k1=k1, k2=k2, alpha=alpha, r_R=R.r_R, mutant=label,
                                     chi=chi, lam=lam, theta=th, lam_t=lt, r_X=r, Lambda=R.payoff(chi, r),
                                     r_X_iid=R.rho_iid(chi), Lambda_iid=R.payoff(chi, R.rho_iid(chi)),
                                     Lambda_odisc05=R.odisc(0.5)[2]))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'theta_scan.csv', index=False)
    return df


# ----------------------------------------------------------------------------
# 3. Landscapes Lambda(chi, lam_t)
# ----------------------------------------------------------------------------
def landscapes():
    chis = np.linspace(0.005, 0.995, 199)
    lams = np.linspace(-1.0, 0.995, 400)
    store = {}
    for norm, alpha in (('SJ', 1.0), ('SJ', 0.8), ('SC', 1.0), ('SC', 0.8), ('SH', 0.8), ('SS', 0.8)):
        k1, k2 = tcm.SELECTED_DEPTHS[norm]
        R = tcm.Resident(norm, k1, k2, alpha, 1.0)
        C, Lm = np.meshgrid(chis, lams, indexing='ij')
        feas = Lm >= tcm.lambda_min(C) - 1e-12
        rho = np.full(C.shape, np.nan)
        rho[feas] = R.rho_batch(C[feas], Lm[feas])
        lam_payoff = R.r_R - C + BC * (rho - R.r_R)
        key = f'{norm}_{alpha}'
        store[f'{key}_rho'] = rho
        store[f'{key}_Lambda'] = lam_payoff
        store[f'{key}_meta'] = np.array([R.r_R, R.Phi_C, R.Phi_D, k1, k2, alpha])
        # near-resident zoom
        cz = R.r_R * (1 - np.geomspace(1e-5, 0.2, 120))
        lz = np.linspace(-0.25, 0.25, 201)
        Cz, Lz = np.meshgrid(cz, lz, indexing='ij')
        fz = Lz >= tcm.lambda_min(Cz) - 1e-12
        rz = np.full(Cz.shape, np.nan)
        rz[fz] = R.rho_batch(Cz[fz], Lz[fz])
        store[f'{key}_zoom_chi'] = cz
        store[f'{key}_zoom_lam'] = lz
        store[f'{key}_zoom_Lambda'] = R.r_R - Cz + BC * (rz - R.r_R)
    np.savez_compressed(OUT / 'landscapes.npz', chi=chis, lam=lams, **store)
    return store


# ----------------------------------------------------------------------------
# 4. Security by regime across norms
# ----------------------------------------------------------------------------
def security_scan():
    rows = []
    alphas = np.round(np.linspace(0, 1, 101), 5)
    for norm in NORMS:
        for dep in ((1, 1), tcm.SELECTED_DEPTHS[norm]):
            k1, k2 = dep
            for alpha in alphas:
                st = tcm.resident_state(norm, k1, k2, alpha, 1.0)
                if st is None:
                    continue
                R = tcm.Resident(norm, k1, k2, alpha, 1.0)
                si = S.security(R, 'iid')
                sp = S.security(R, 'persistent')
                rC, rD = R.R(R.Phi_C), R.R(R.Phi_D)
                row = dict(norm=norm, k1=k1, k2=k2, alpha=alpha, r_R=R.r_R, M=BC * R.DeltaPhi * R.Rprime,
                           H0=si['H0'], Hinf_iid=si['Hinf'], Hinf_persistent=sp['Hinf'],
                           Hgrid_persistent=sp['Hgrid'], persistent_argmin_chi=sp['chi_at'],
                           persistent_argmin_lam=sp['lam_at'],
                           chord_gap=R.r_R - (R.r_R * rC + (1 - R.r_R) * rD),
                           Lambda_ALLC=R.payoff(1.0, rC), Lambda_ALLD=R.payoff(0.0, rD))
                h = 1e-5
                row['drho_dlam_at_rR'] = (R.rho(R.r_R, h) - R.rho(R.r_R, -h)) / (2 * h)
                for reg, th, tag in (('complete', None, 'complete'), ('theta', 0.1, 'theta0.1'),
                                     ('theta', 0.01, 'theta0.01'), ('theta', 0.001, 'theta0.001'),
                                     ('persistent', None, 'persistent'), ('iid', None, 'iid')):
                    m = S.max_payoff(R, reg, th, bc=BC)
                    row[f'Lmax_{tag}'] = m['Lmax']
                    row[f'Lmax_{tag}_chi'] = m['chi_at']
                    row[f'Lmax_{tag}_lam'] = m['lam_at']
                    if reg in ('complete', 'theta'):
                        sx = S.security(R, reg, th)
                        row[f'edge_gain_{tag}'] = sx['edge_gain']
                rows.append(row)
            print('security', norm, dep, flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'security_by_regime.csv', index=False)
    return df


# ----------------------------------------------------------------------------
# 5. Depth dependence (SJ) and b/c dependence
# ----------------------------------------------------------------------------
def depth_scan():
    rows = []
    for k1 in range(0, 6):
        for k2 in range(0, 6):
            for alpha in (1.0, 0.8):
                st = tcm.resident_state('SJ', k1, k2, alpha, 1.0)
                if st is None or st['r_R'] < 0.9:
                    rows.append(dict(norm='SJ', k1=k1, k2=k2, alpha=alpha, high_root=False))
                    continue
                R = tcm.Resident('SJ', k1, k2, alpha, 1.0)
                row = dict(norm='SJ', k1=k1, k2=k2, alpha=alpha, high_root=True, r_R=R.r_R,
                           Lambda_alt_complete=R.payoff(0.5, R.rho(0.5, -1.0)),
                           Lambda_iid05=R.payoff(0.5, R.rho_iid(0.5)),
                           Lambda_odisc05=R.odisc(0.5)[2],
                           Hinf_iid=S.security(R, 'iid')['Hinf'],
                           Hinf_persistent=S.security(R, 'persistent')['Hinf'])
                m = S.max_payoff(R, 'complete')
                row.update(Lmax_complete=m['Lmax'], Lmax_complete_chi=m['chi_at'], Lmax_complete_lam=m['lam_at'])
                m = S.max_payoff(R, 'iid')
                row.update(Lmax_iid=m['Lmax'])
                rows.append(row)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'depth_scan_SJ.csv', index=False)
    return df


def bc_scan():
    """Alternator under complete observation vs O-DISC family, SJ(4,3) and SC(2,0), across b/c."""
    rows = []
    for norm in ('SC', 'SH', 'SJ', 'SS'):
        k1, k2 = tcm.SELECTED_DEPTHS[norm]
        for alpha in np.round(np.linspace(0.5, 1.0, 51), 4):
            st = tcm.resident_state(norm, k1, k2, alpha, 1.0)
            if st is None:
                continue
            R = tcm.Resident(norm, k1, k2, alpha, 1.0)
            if R.r_R < 0.5:
                continue
            Hi = S.security(R, 'iid')['Hinf']
            rows.append(dict(norm=norm, k1=k1, k2=k2, alpha=alpha, r_R=R.r_R,
                             bc_crit_odisc_family=1 / Hi if Hi > 0 else np.inf,
                             bc_star_alt_complete=bc_star(R.r_R, 0.5, R.rho(0.5, -1.0)),
                             bc_star_iid05=bc_star(R.r_R, 0.5, R.rho_iid(0.5)),
                             bc_star_odisc05=bc_star(R.r_R, 0.5 * R.r_R, R.rho_iid(0.5 * R.r_R))))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'bc_thresholds.csv', index=False)
    return df


def small_v_check():
    """Leading-order temporal sensitivity near good standing (Proposition): for beta = 1,
    d R / d eps |_{eps=0} = -alpha(1-alpha) v + O(v^2) (k1 >= 2), -(alpha + k2) v (k1 = 1)."""
    rows = []
    for (k1, k2) in ((2, 0), (3, 0), (4, 3), (1, 2), (1, 1), (2, 2)):
        for alpha in (0.5, 0.8):
            for v in (1e-2, 1e-3, 1e-4):
                u = 1 - v
                h = 1e-7
                f = lambda e: float(tcm.markov_input_map(u + e * v, v + e * u, alpha, 1.0, k1, k2))
                d = (f(h) - f(-h)) / (2 * h)
                lead = -alpha * (1 - alpha) * v if k1 >= 2 else -(alpha + k2) * v
                rows.append(dict(k1=k1, k2=k2, alpha=alpha, v=v, dR_deps=d, leading=lead, ratio=d / lead))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / 'small_v_sensitivity.csv', index=False)
    return df


if __name__ == '__main__':
    t0 = time.time()
    christian(); print('christian', time.time() - t0, flush=True)
    implication_bands(); print('bands', time.time() - t0, flush=True)
    theta_scan(); print('theta', time.time() - t0, flush=True)
    small_v_check(); print('small v', time.time() - t0, flush=True)
    landscapes(); print('landscapes', time.time() - t0, flush=True)
    bc_scan(); print('bc', time.time() - t0, flush=True)
    depth_scan(); print('depth', time.time() - t0, flush=True)
    security_scan(); print('security', time.time() - t0, flush=True)
    meta = dict(b_over_c=BC, e1=0.02, e2=0.02, beta=1.0, security_delta_grid=S.DELTA.tolist(),
                security_lam_pos=S.T_POS.tolist(), security_lam_neg_fraction=S.T_NEG.tolist())
    (OUT / 'analysis_config.json').write_text(json.dumps(meta, indent=1))

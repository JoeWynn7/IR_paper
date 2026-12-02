"""Homogeneous-DISC residents, rare unconditional mutants and opportunistic discriminators for both updating rules.

Definitions follow Supplementary Notes 3-4 of the manuscript; only the reputation map changes with the rule.
  F(r) = R(u_R(r)) - r,  u_R(r) = r Phi_C(r) + (1 - r) Phi_D(r)                         (Eq. S21)
  rare ALLD / ALLC: r = R(Phi_D*), R(Phi_C*); lambda_X and thresholds R_L, R_U        (Eqs. S38-S40)
  O-DISC: Lambda(delta) = delta r_R - (b/c)[r_R - R(u_R - delta r_R DeltaPhi)]        (Eq. S45)
  H(delta) = [r_R - r_X(delta)]/(delta r_R), H(0) = DeltaPhi R'(u_R), H_min = min H     (Eqs. S48-S49)
  secure alpha: strictly stable high resident (F = 0, F' < 0) with (b/c) H_min >= 1    (Supplementary Section 4.4)
Roots of F are located by the extrema-first method of the verified Extended Data Fig. 2 notebook: critical points
of F are found from sign changes of F' on a fine grid, F is monotone between them, and each monotone interval is
searched for one root (Brent). The resident of the invasion analyses is the highest stable root, which is the root
reached by relaxation from r = 1 whenever F(1) < 0.
"""
import os, sys
import numpy as np
from scipy.optimize import brentq, root

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rules

NORMS = {'SC': (1., 0.), 'SH': (0., 0.), 'SJ': (0., 1.), 'SS': (1., 1.)}


def assessment_terms(norm, e1=0.02, e2=0.02):
    p, q = NORMS[norm]
    eps = (1.0 - e1) * (1.0 - e2) + e1 * e2
    return eps, p * (eps - e2) + q * (1.0 - eps - e2) + e2, e2, q * (1.0 - 2.0 * e2) + e2   # CG, CB, DG, DB


def u_resident(r, T):
    cg, cb, dg, db = T
    r = np.asarray(r, float)
    return r * r * cg + r * (1 - r) * (cb + dg) + (1 - r) ** 2 * db


def du_resident(r, T):
    cg, cb, dg, db = T
    r = np.asarray(r, float)
    return 2 * r * cg + (1 - 2 * r) * (cb + dg) - 2 * (1 - r) * db


class Record:
    """Reputation map of one record architecture (depths, strengths, rule)."""
    def __init__(self, k1, k2, alpha=1.0, beta=1.0, rule='reset'):
        self.k1, self.k2, self.alpha, self.beta, self.rule = int(k1), int(k2), float(alpha), float(beta), rule
        self.instantaneous = (rule == 'reset' and alpha == 0.0 and beta == 0.0) or (k1 == 0 and k2 == 0)

    def R(self, u):
        if self.instantaneous:
            return np.clip(np.asarray(u, float), 0, 1) if np.ndim(u) else float(np.clip(u, 0, 1))
        return rules.response(u, self.k1, self.k2, self.alpha, self.beta, self.rule)

    def bad(self, u):
        if self.instantaneous:
            return 1.0 - (np.clip(np.asarray(u, float), 0, 1) if np.ndim(u) else float(np.clip(u, 0, 1)))
        return rules.bad_mass(u, self.k1, self.k2, self.alpha, self.beta, self.rule)

    def R_dR(self, u):
        if self.instantaneous:
            u = np.clip(np.asarray(u, float), 0, 1)
            return (u, np.ones_like(u)) if np.ndim(u) else (float(u), 1.0)
        return rules.response_and_derivative(u, self.k1, self.k2, self.alpha, self.beta, self.rule)


def resident_roots(norm, rec, e1=0.02, e2=0.02, n_grid=4001):
    """All roots of F on [0, 1] with their stability class (F' < 0 stable)."""
    T = assessment_terms(norm, e1, e2)
    F = lambda r: float(rec.R(u_resident(r, T))) - r
    def dF(r):
        R, dR = rec.R_dR(u_resident(r, T))
        return float(dR) * float(du_resident(r, T)) - 1.0
    g = np.linspace(0, 1, n_grid)
    R, dR = rec.R_dR(u_resident(g, T))
    Fg, dFg = R - g, dR * du_resident(g, T) - 1.0
    crit = [float(g[i]) for i in np.flatnonzero(dFg == 0)]
    for i in np.flatnonzero(np.signbit(dFg[:-1]) != np.signbit(dFg[1:])):
        try:
            crit.append(brentq(dF, g[i], g[i + 1], xtol=1e-15))
        except ValueError:
            pass
    bounds = sorted(set([0.0, 1.0] + crit))
    roots = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        fa, fb = F(a), F(b)
        if fa == 0.0:
            roots.append(a)
        if fa * fb < 0:
            roots.append(brentq(F, a, b, xtol=1e-15, rtol=1e-15))
    if F(1.0) == 0.0:
        roots.append(1.0)
    # near-tangent roots (folds): critical points where |F| is tiny
    near = [c for c in crit if abs(F(c)) < 1e-10]
    roots = sorted(set(round(x, 14) for x in roots + near))
    out = []
    for x in roots:
        d = dF(x)
        out.append(dict(r=x, F=F(x), dF=d, stable=d < -1e-9, near_fold=abs(d) <= 1e-9))
    return out


def resident(norm, rec, e1=0.02, e2=0.02, branch='high'):
    """Highest (or lowest) strictly stable root with derived quantities; None if no stable root."""
    T = assessment_terms(norm, e1, e2)
    roots = resident_roots(norm, rec, e1, e2)
    stable = [x for x in roots if x['stable']]
    if not stable:
        return None
    x = (max if branch == 'high' else min)(stable, key=lambda z: z['r'])
    r = x['r']
    cg, cb, dg, db = T
    phiC, phiD = r * cg + (1 - r) * cb, r * dg + (1 - r) * db
    u = r * phiC + (1 - r) * phiD
    Ru, dRu = rec.R_dR(u)
    return dict(r_R=r, u_R=u, Phi_C=phiC, Phi_D=phiD, DeltaPhi=phiC - phiD, Rprime=float(dRu), flow_derivative=x['dF'],
                n_roots=len(roots), n_stable=len(stable), roots=[z['r'] for z in roots],
                stable_roots=[z['r'] for z in stable])


def unconditional(norm, rec, b_over_c=5.0, e1=0.02, e2=0.02, res=None):
    """Rare ALLD and ALLC in the high-resident population: reputations, invasion fitnesses, thresholds (c = 1)."""
    res = resident(norm, rec, e1, e2) if res is None else res
    if res is None:
        return None
    r = res['r_R']
    rD, rC = float(rec.R(res['Phi_D'])), float(rec.R(res['Phi_C']))
    # differences from bad-image masses (no cancellation when r_R and r_ALLC are both close to 1)
    bR, bD, bC = float(rec.bad(res['u_R'])), float(rec.bad(res['Phi_D'])), float(rec.bad(res['Phi_C']))
    gapD, gapC = bD - bR, bR - bC                                       # r_R - r_ALLD, r_ALLC - r_R
    lam_D = (1 - e1) * (r - b_over_c * gapD)                            # (1-e1)[c r_R - b (r_R - r_ALLD)], c = 1
    lam_C = (1 - e1) * (b_over_c * gapC - bR)                           # (1-e1)[b (r_ALLC - r_R) - c (1 - r_R)]
    RL = r / gapD if gapD > 0 else np.inf
    RU = bR / gapC if gapC > 0 else np.inf
    return dict(r_R=r, r_ALLD=rD, r_ALLC=rC, lambda_ALLD=lam_D, lambda_ALLC=lam_C, R_L=RL, R_U=RU,
                chord_open=bool(RL < RU), gap_ALLC=gapC)


DELTA_GRID = np.unique(np.r_[np.linspace(0, 1, 4001), np.linspace(0, .025, 1001), np.geomspace(1e-9, 1e-3, 100)])


def odisc(norm, rec, b_over_c=5.0, e1=0.02, e2=0.02, res=None, delta=DELTA_GRID):
    """Invasion payoff Lambda(delta) of O-DISC, the invasion window, H(0), H_min (with location) and M."""
    res = resident(norm, rec, e1, e2) if res is None else res
    if res is None:
        return None
    r, u, dP = res['r_R'], res['u_R'], res['DeltaPhi']
    d = np.asarray(delta, float)
    bad_R = float(rec.bad(u))
    loss = np.asarray(rec.bad(u - d * r * dP), float) - bad_R           # r_R - r_X(delta), without cancellation
    lam = d * r - b_over_c * loss
    lam[d == 0] = 0.0
    with np.errstate(divide='ignore', invalid='ignore'):
        H = np.where(d > 0, loss / (d * r), dP * res['Rprime'])
    H0 = dP * res['Rprime']
    H[d == 0] = H0
    # refine the minimum of H around the grid minimum (continuous in delta)
    j = int(np.argmin(H))
    Hmin, dmin = float(H[j]), float(d[j])
    if 0 < j < len(d) - 1:
        from scipy.optimize import minimize_scalar
        f = lambda x: (float(rec.bad(u - x * r * dP)) - bad_R) / (x * r)
        m = minimize_scalar(f, bounds=(d[j - 1], d[j + 1]), method='bounded', options={'xatol': 1e-12})
        if m.fun < Hmin:
            Hmin, dmin = float(m.fun), float(m.x)
    # positive intervals of Lambda; values within NOISE of zero are treated as neutral (rounding level)
    NOISE = 1e-12
    Lf = lambda x: float(x * r - b_over_c * (np.asarray(rec.bad(np.array([u - x * r * dP])), float)[0] - bad_R))
    sgn = np.where(np.abs(lam) < NOISE, 0.0, np.sign(lam))
    nz = np.flatnonzero(sgn != 0)
    zeros = []
    for i0, i1 in zip(nz[:-1], nz[1:]):
        if sgn[i0] != sgn[i1]:
            try:
                zeros.append(brentq(Lf, d[i0], d[i1], xtol=2e-13))
            except ValueError:
                zeros.append(0.5 * (d[i0] + d[i1]))
    zeros = sorted(zeros)
    bounds = [0.0, *zeros, 1.0]
    intervals = [(a, b) for a, b in zip(bounds[:-1], bounds[1:]) if Lf(0.5 * (a + b)) > NOISE]
    return dict(r_R=r, H0=H0, H_min=Hmin, delta_at_Hmin=dmin, M=b_over_c * H0,
                lambda_prime_0=r * (1 - b_over_c * H0), lambda_1=float(lam[-1]),
                delta_c=max((b for a, b in intervals), default=0.0), positive_intervals=intervals,
                zero_crossings=zeros, secure=bool(b_over_c * Hmin >= 1 - 1e-10),
                b_over_c_critical=(1.0 / Hmin if Hmin > 0 else np.inf), delta=d, Lambda=lam, H=H)


def find_folds(norm, k1, k2, beta, rule, e1=0.02, e2=0.02, a_grid=np.linspace(0.02, 0.98, 25),
               r_grid=np.linspace(0.05, 0.99, 20)):
    """Folds (F = 0, F' = 0) of homogeneous-DISC reputation branches in the (r, alpha) plane."""
    T = assessment_terms(norm, e1, e2)
    def eqs(x):
        r, a = x
        if not (0 <= a <= 1 and 0 <= r <= 1):
            return [1e3, 1e3]
        R, dR = rules.response_and_derivative(float(u_resident(r, T)), k1, k2, a, beta, rule)
        return [R - r, dR * float(du_resident(r, T)) - 1.0]
    found = []
    for a0 in a_grid:
        for r0 in r_grid:
            with np.errstate(all='ignore'):
                fit = root(eqs, [r0, a0], tol=1e-13)
            if fit.success and 0 < fit.x[0] < 1 and 0 < fit.x[1] < 1 and max(abs(np.asarray(eqs(fit.x)))) < 1e-10:
                if not any(np.hypot(*(fit.x - f)) < 1e-6 for f in found):
                    found.append(fit.x.copy())
    return sorted([(float(r), float(a)) for r, a in found], key=lambda z: z[1])


def security_state(norm, k1, k2, alpha, beta, rule, b_over_c=5.0, e1=0.02, e2=0.02):
    """Security of the high resident against the O-DISC family at tolerance strength alpha."""
    rec = Record(k1, k2, alpha, beta, rule)
    res = resident(norm, rec, e1, e2)
    if res is None:
        return dict(alpha=alpha, r_R=np.nan, H_min=np.nan, H0=np.nan, delta_c=np.nan, secure=False)
    o = odisc(norm, rec, b_over_c, e1, e2, res=res)
    return dict(alpha=alpha, r_R=res['r_R'], H_min=o['H_min'], H0=o['H0'], delta_c=o['delta_c'], secure=o['secure'],
                delta_at_Hmin=o['delta_at_Hmin'], n_stable=res['n_stable'])


def secure_intervals(norm, k1, k2, beta=1.0, rule='reset', b_over_c=5.0, e1=0.02, e2=0.02, n_grid=201, tol=1e-11):
    """Secure set of alpha in [0, 1]: list of intervals with boundary types.
    Boundaries are located by bisection of the security indicator and classified as 'fold' (the high resident
    reputation jumps across the boundary; the endpoint is excluded) or 'invasion' ((b/c) H_min = 1; included)."""
    grid = np.linspace(0, 1, n_grid)
    states = [security_state(norm, k1, k2, a, beta, rule, b_over_c, e1, e2) for a in grid]
    sec = np.array([s['secure'] for s in states])
    def bisect(a, b, sa):
        lo, hi = a, b
        while hi - lo > tol:
            mid = 0.5 * (lo + hi)
            if security_state(norm, k1, k2, mid, beta, rule, b_over_c, e1, e2)['secure'] == sa:
                lo = mid
            else:
                hi = mid
        return lo, hi
    out = []
    i = 0
    while i < n_grid:
        if not sec[i]:
            i += 1
            continue
        j = i
        while j + 1 < n_grid and sec[j + 1]:
            j += 1
        if i == 0:
            lo_a, lo_type, lo_inc = 0.0, 'domain', True
        else:
            l, h = bisect(grid[i - 1], grid[i], False)
            rl = security_state(norm, k1, k2, l, beta, rule, b_over_c, e1, e2)['r_R']
            rh = security_state(norm, k1, k2, h, beta, rule, b_over_c, e1, e2)['r_R']
            jump = not (np.isfinite(rl) and abs(rh - rl) < 1e-4)
            lo_a, lo_type, lo_inc = 0.5 * (l + h), ('fold' if jump else 'invasion'), (not jump)
        if j == n_grid - 1:
            hi_a, hi_type, hi_inc = 1.0, 'domain', True
        else:
            l, h = bisect(grid[j], grid[j + 1], True)
            rl = security_state(norm, k1, k2, l, beta, rule, b_over_c, e1, e2)['r_R']
            rh = security_state(norm, k1, k2, h, beta, rule, b_over_c, e1, e2)['r_R']
            jump = not (np.isfinite(rh) and abs(rh - rl) < 1e-4)
            hi_a, hi_type, hi_inc = 0.5 * (l + h), ('fold' if jump else 'invasion'), (not jump)
        out.append(dict(alpha_lower=lo_a, lower_type=lo_type, lower_included=lo_inc,
                        alpha_upper=hi_a, upper_type=hi_type, upper_included=hi_inc))
        i = j + 1
    return out, states


def generous_edge_equilibrium(norm, rec, b_over_c=5.0, e1=0.02, e2=0.02):
    """Stable ALLC-DISC edge equilibrium (Pi_ALLC = Pi_DISC) and the growth rate of rare ALLD there
    (Supplementary Table S5 protocol), using all-good relaxed reputations at each edge composition."""
    import irsim_rules as E
    p = E.params(norm, rec.k1, rec.k2, rec.alpha, rec.beta, e1, e2, b_over_c, 1.0, rule=rec.rule)
    def pay(fc):
        f = np.array([[fc, 0.0, 1 - fc]])
        R, _ = E.reputations(p, f)
        rc, rd, rr = R[0]
        g = fc * rc + (1 - fc) * rr
        s = 1 - e1
        P0 = s * (b_over_c * (fc + (1 - fc) * rc) - 1)
        P1 = s * b_over_c * (fc + (1 - fc) * rd)
        P2 = s * (b_over_c * (fc + (1 - fc) * rr) - g)
        Pm = fc * P0 + (1 - fc) * P2
        return P0 - P2, P1 - Pm, fc + (1 - fc) * g
    grid = np.linspace(1e-5, 1 - 1e-5, 801)
    vals = np.array([pay(x)[0] for x in grid])
    eq = []
    for i in np.flatnonzero(np.sign(vals[:-1]) * np.sign(vals[1:]) < 0):
        x = brentq(lambda z: pay(z)[0], grid[i], grid[i + 1], xtol=1e-12)
        stable = vals[i] > 0 > vals[i + 1]      # ALLC advantage positive below, negative above
        d, gD, rho = pay(x)
        eq.append(dict(f_ALLC=x, edge_stable=bool(stable), ALLD_growth=gD, rho_int=rho))
    return eq, vals[0]

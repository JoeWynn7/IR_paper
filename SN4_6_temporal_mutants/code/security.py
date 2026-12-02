"""Security of a resident against Markov mutants with chi < r_R, by regime.

A regime is a feasible set of sampled correlations lam_t for each chi:
  'iid'        lam_t = 0                       (fixed behaviour, N -> infinity; = O-DISC family)
  'persistent' 0 <= lam_t < 1                  (correlation time may scale with N; N -> infinity)
  'theta'      lam_theta(lambda_min(chi)) <= lam_t < 1   (observation probability theta)
  'complete'   lambda_min(chi) <= lam_t < 1    (complete observation, theta = 1)
H(chi, lam_t) = (r_R - rho)/(r_R - chi); secure iff inf H >= c/b (Proposition S8 analogue).
"""
import numpy as np
import tcm

DELTA = np.unique(np.r_[np.geomspace(1e-6, 1e-2, 31), np.linspace(0.01, 1.0, 199)])
T_POS = np.unique(np.r_[0.0, np.geomspace(1e-5, 0.5, 26), 1 - np.geomspace(1e-4, 0.5, 24), 1.0])
T_NEG = np.unique(np.r_[np.geomspace(1e-5, 1.0, 30)])
NEUTRAL_TOL = 1e-10   # reputation units; lam_t = 1 handled by the exact chord limit


def regime_lams(chi, regime, theta=None):
    lm = float(tcm.lambda_min(chi))
    pos = T_POS
    if regime == 'iid':
        return np.array([0.0])
    if regime == 'persistent':
        return pos
    if regime == 'complete':
        return np.r_[lm * T_NEG, pos]
    if regime == 'theta':
        lo = float(tcm.lambda_theta(lm, theta))
        return np.r_[lo * T_NEG, pos]
    raise ValueError(regime)


def security(R, regime, theta=None, chi_max=None):
    """Return dict with inf H, its location, and the value at chi -> r_R."""
    rr = R.r_R
    chis, lams, dels = [], [], []
    for d in DELTA:
        chi = rr * (1 - d)
        ls = regime_lams(chi, regime, theta)
        chis.append(np.full(ls.size, chi)); lams.append(ls); dels.append(np.full(ls.size, d))
    chis = np.concatenate(chis); lams = np.concatenate(lams); dels = np.concatenate(dels)
    rho = np.empty(chis.size)
    one = lams >= 1 - 1e-12
    rho[~one] = R.rho_batch(chis[~one], lams[~one])
    rho[one] = [tcm.chord_reputation(c, R.Phi_C, R.Phi_D, R.k1, R.k2, R.alpha, R.beta) for c in chis[one]]
    H = (rr - rho) / (rr - chis)
    j = int(np.argmin(H))
    h0 = R.DeltaPhi * R.Rprime                      # iid limit chi -> r_R
    # at chi = r_R exactly: any lam_t != 0 with rho > r_R gives H -> -infinity
    edge = regime_lams(rr, regime, theta)
    edge = edge[edge != 0]
    gain_edge = np.empty(edge.size) if edge.size else np.array([0.0])
    if edge.size:
        num = edge < 1
        gain_edge[num] = R.rho_batch(np.full(int(num.sum()), rr), edge[num]) - rr
        gain_edge[~num] = tcm.chord_reputation(rr, R.Phi_C, R.Phi_D, R.k1, R.k2, R.alpha, R.beta) - rr
    k = int(np.argmax(gain_edge))
    # gains below NEUTRAL_TOL are treated as numerically neutral (cf. SN 7: 1e-10 convention)
    return dict(Hinf=min(float(H[j]), h0) if gain_edge[k] <= NEUTRAL_TOL else -np.inf,
                Hgrid=float(H[j]), chi_at=float(chis[j]), lam_at=float(lams[j]), H0=h0,
                edge_gain=float(gain_edge[k]), edge_lam=float(edge[k]) if edge.size else 0.0)


def max_payoff(R, regime, theta=None, bc=None, chi_hi=None):
    """Maximal invasion payoff over Markov mutants with chi in [0, chi_hi] (default r_R)."""
    bc = R.bc if bc is None else bc
    rr = R.r_R
    chi_hi = rr if chi_hi is None else chi_hi
    chis_g = np.unique(np.r_[chi_hi * (1 - DELTA), chi_hi])
    chis, lams = [], []
    for chi in chis_g:
        ls = regime_lams(chi, regime, theta)
        chis.append(np.full(ls.size, chi)); lams.append(ls)
    chis = np.concatenate(chis); lams = np.concatenate(lams)
    one = lams >= 1 - 1e-12
    rho = np.empty(chis.size)
    rho[~one] = R.rho_batch(chis[~one], lams[~one])
    rho[one] = [tcm.chord_reputation(c, R.Phi_C, R.Phi_D, R.k1, R.k2, R.alpha, R.beta) for c in chis[one]]
    lam_pay = rr - chis + bc * (rho - rr)
    j = int(np.argmax(lam_pay))
    return dict(Lmax=float(lam_pay[j]), chi_at=float(chis[j]), lam_at=float(lams[j]))

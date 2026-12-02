"""Temporally correlated mutants (Supplementary Note 4.6).

Mean-field theory for a rare mutant whose intended actions at its successive
donation opportunities follow a two-state Markov chain, in a homogeneous DISC
population at its selected high-reputation root.

The resident quantities (reputation map, assessment probabilities, root
selection) are copied from the verified Figure 5 notebook
(verified/figure5_ed7/Figure5_Opportunistic_Invasion.ipynb) and are
parameterised by the error rates; nothing in the verified package is changed.

Notation follows Supplementary Note 4:
    r_R, u_R, Phi_C, Phi_D, DeltaPhi  resident quantities
    chi                                stationary intended-cooperation probability
    lam                                lag-one correlation of the action chain per
                                       donation opportunity (second eigenvalue)
    theta                              probability that a given observer observes a
                                       given donation opportunity of the mutant
    lam_t                              correlation of the sampled (observed) chain
    rho(chi, lam_t)                    stationary reputation of the mutant
"""
from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

NORM_PARAMETERS = {'SC': (1., 0.), 'SH': (0., 0.), 'SJ': (0., 1.), 'SS': (1., 1.)}
SELECTED_DEPTHS = {'SC': (2, 0), 'SH': (3, 0), 'SJ': (4, 3), 'SS': (1, 2)}
ROOT_GRID = np.linspace(0, 1, 4001)


# ----------------------------------------------------------------------------
# Verified resident theory (identical formulas to the Figure 5 notebook)
# ----------------------------------------------------------------------------
def reputation_map(u, alpha, beta, k1, k2):
    u = np.asarray(u, dtype=float)
    v = 1.0 - u
    denominator = v**k1 + u**k2 - v**k1 * u**k2
    warning = sum((alpha * v)**m for m in range(1, k1 + 1))
    suspicious = sum(u**n * (1.0 - beta**n) for n in range(1, k2 + 1))
    numerator = u**(k2 + 1) * (1.0 + warning) + v**(k1 + 1) * suspicious
    return numerator / denominator


def reputation_map_derivative(u, alpha, beta, k1, k2):
    u = np.asarray(u, dtype=float)
    v = 1.0 - u
    warning = sum((alpha * v)**m for m in range(1, k1 + 1))
    warning_prime = sum(-m * alpha**m * v**(m - 1) for m in range(1, k1 + 1))
    suspicious = sum(u**n * (1.0 - beta**n) for n in range(1, k2 + 1))
    suspicious_prime = sum(n * u**(n - 1) * (1.0 - beta**n) for n in range(1, k2 + 1))
    denominator = v**k1 + u**k2 - v**k1 * u**k2
    denominator_prime = np.zeros_like(u)
    if k1:
        denominator_prime = denominator_prime - k1 * v**(k1 - 1) + k1 * v**(k1 - 1) * u**k2
    if k2:
        denominator_prime = denominator_prime + k2 * u**(k2 - 1) - k2 * v**k1 * u**(k2 - 1)
    numerator = u**(k2 + 1) * (1.0 + warning) + v**(k1 + 1) * suspicious
    numerator_prime = ((k2 + 1) * u**k2 * (1.0 + warning) + u**(k2 + 1) * warning_prime
                       - (k1 + 1) * v**k1 * suspicious + v**(k1 + 1) * suspicious_prime)
    return (numerator_prime * denominator - numerator * denominator_prime) / denominator**2


def assessment_terms(norm, e1=0.02, e2=0.02):
    """(P+_{C|G}, P+_{C|B}, P+_{D|G}, P+_{D|B}), Supplementary Table S1."""
    p, q = NORM_PARAMETERS[norm]
    epsilon = (1.0 - e1) * (1.0 - e2) + e1 * e2
    p_cg = epsilon
    p_cb = p * (epsilon - e2) + q * (1.0 - epsilon - e2) + e2
    p_dg = e2
    p_db = q * (1.0 - 2.0 * e2) + e2
    return p_cg, p_cb, p_dg, p_db


def resident_phi(r, terms):
    p_cg, p_cb, p_dg, p_db = terms
    return r * r * p_cg + r * (1.0 - r) * (p_cb + p_dg) + (1.0 - r)**2 * p_db


def resident_phi_prime(r, terms):
    p_cg, p_cb, p_dg, p_db = terms
    return 2.0 * r * p_cg + (1.0 - 2.0 * r) * (p_cb + p_dg) - 2.0 * (1.0 - r) * p_db


def resident_state(norm, k1, k2, alpha, beta, e1=0.02, e2=0.02, root_grid=ROOT_GRID):
    """Highest strictly stable resident root (the Figure 5 / ED Fig. 8 convention).

    Returns None if no strictly stable root exists."""
    terms = assessment_terms(norm, e1, e2)

    def residual(r):
        return float(reputation_map(resident_phi(r, terms), alpha, beta, k1, k2) - r)

    values = reputation_map(resident_phi(root_grid, terms), alpha, beta, k1, k2) - root_grid
    roots = []
    for left, right, y_left, y_right in zip(root_grid[:-1], root_grid[1:], values[:-1], values[1:]):
        if y_left == 0.0:
            roots.append(float(left))
        elif y_left * y_right < 0.0:
            roots.append(float(brentq(residual, left, right, xtol=2e-14)))
    if abs(values[-1]) < 2e-12:
        roots.append(1.0)
    roots = sorted({round(root, 13) for root in roots})
    stable = []
    for r in roots:
        phi = resident_phi(r, terms)
        fd = float(reputation_map_derivative(phi, alpha, beta, k1, k2)) * resident_phi_prime(r, terms) - 1.0
        if fd < 0.0:
            stable.append((r, fd))
    if not stable:
        return None
    r, fd = max(stable, key=lambda item: item[0])
    p_cg, p_cb, p_dg, p_db = terms
    phi_c = r * p_cg + (1.0 - r) * p_cb
    phi_d = r * p_dg + (1.0 - r) * p_db
    u_r = resident_phi(r, terms)
    return dict(norm=norm, k1=k1, k2=k2, alpha=alpha, beta=beta, e1=e1, e2=e2,
                r_R=r, u_R=u_r, Phi_C=phi_c, Phi_D=phi_d, DeltaPhi=phi_c - phi_d,
                Rprime=float(reputation_map_derivative(u_r, alpha, beta, k1, k2)),
                flow_derivative=fd, root_count=len(roots))


# ----------------------------------------------------------------------------
# Latent record (Supplementary Table S2) as matrices
# ----------------------------------------------------------------------------
def record_matrices(k1, k2, alpha, beta):
    """T^+, T^- and sigma in the order (G, W_1..W_k1, B, S_1..S_k2)."""
    n = k1 + k2 + 2
    b = k1 + 1
    tp = np.zeros((n, n))
    tm = np.zeros((n, n))
    tp[0, 0] = 1.0
    tm[0, 1 if k1 > 0 else b] = 1.0
    for m in range(1, k1 + 1):
        tp[m, 0] = 1.0
        tm[m, m + 1 if m < k1 else b] = 1.0
    tp[b, b + 1 if k2 > 0 else 0] = 1.0
    tm[b, b] = 1.0
    for j in range(1, k2 + 1):
        s = b + j
        tp[s, s + 1 if j < k2 else 0] = 1.0
        tm[s, b] = 1.0
    sigma = np.empty(n)
    sigma[0] = 1.0
    sigma[1:b] = [alpha**m for m in range(1, k1 + 1)]
    sigma[b] = 0.0
    sigma[b + 1:] = [1.0 - beta**j for j in range(1, k2 + 1)]
    return tp, tm, sigma


def stationary(matrix):
    """Stationary row vector of an irreducible stochastic matrix (dense solve)."""
    n = matrix.shape[0]
    a = matrix.T - np.eye(n)
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    return np.linalg.solve(a, rhs)


# ----------------------------------------------------------------------------
# Behaviour: two-state Markov chain and its sampled version
# ----------------------------------------------------------------------------
def lambda_min(chi):
    """Most negative lag-one correlation compatible with a stationary probability chi."""
    chi = np.asarray(chi, dtype=float)
    lo, hi = np.minimum(chi, 1 - chi), np.maximum(chi, 1 - chi)
    return -np.divide(lo, hi, out=np.zeros_like(lo), where=hi > 0)


def behaviour_kernel(chi, lam):
    """P = Pi + lam*(I-Pi), states ordered (C, D)."""
    pi = np.array([chi, 1.0 - chi])
    proj = np.outer(np.ones(2), pi)
    return proj + lam * (np.eye(2) - proj)


def switching_probabilities(chi, lam):
    """a = P(C->D), b = P(D->C)."""
    return (1.0 - chi) * (1.0 - lam), chi * (1.0 - lam)


def lambda_theta(lam, theta):
    """Correlation of the chain sampled at iid geometric gaps with success probability theta."""
    lam = np.asarray(lam, dtype=float)
    return theta * lam / (1.0 - (1.0 - theta) * lam)


def lambda_scaled(zeta):
    """Limit of lambda_theta when 1-lam = theta/zeta and theta -> 0."""
    zeta = np.asarray(zeta, dtype=float)
    return zeta / (1.0 + zeta)


# ----------------------------------------------------------------------------
# Augmented chain (observed behavioural state x latent record)
# ----------------------------------------------------------------------------
def augmented_matrix(kernel, phi, tp, tm):
    """Epoch chain on (a, l): next observed state a' ~ kernel(a, .),
    assessment positive w.p. phi[a'], record l -> T^+(l) or T^-(l)."""
    na = kernel.shape[0]
    nl = tp.shape[0]
    m = np.zeros((na * nl, na * nl))
    for a in range(na):
        for b in range(na):
            block = kernel[a, b] * (phi[b] * tp + (1.0 - phi[b]) * tm)
            m[a * nl:(a + 1) * nl, b * nl:(b + 1) * nl] = block
    return m


def mutant_reputation(chi, lam_t, phi_c, phi_d, k1, k2, alpha, beta, return_dist=False):
    """rho(chi, lam_t): stationary image probability of a record fed by the sampled chain."""
    tp, tm, sigma = record_matrices(k1, k2, alpha, beta)
    kern = behaviour_kernel(chi, lam_t)
    m = augmented_matrix(kern, (phi_c, phi_d), tp, tm)
    pi = stationary(m)
    nl = tp.shape[0]
    rep = float(pi[:nl] @ sigma + pi[nl:] @ sigma)
    if return_dist:
        return rep, pi.reshape(2, nl)
    return rep


def mutant_reputation_block(chi, lam_t, phi_c, phi_d, k1, k2, alpha, beta):
    """Same quantity from the block (matrix-valued) generalisation of Proposition S1."""
    kern = behaviour_kernel(chi, lam_t)
    dp = kern @ np.diag([phi_c, phi_d])
    dm = kern @ np.diag([1 - phi_c, 1 - phi_d])
    eye = np.eye(2)
    mp = lambda mat, k: np.linalg.matrix_power(mat, k)
    s_minus = sum(mp(dm, j) for j in range(k1 + 1))
    s_plus = sum(mp(dp, j) for j in range(k2 + 1))
    a_g = eye - s_minus @ dp
    a_b = eye - s_plus @ dm
    b1 = mp(dp, k2 + 1)
    b2 = mp(dm, k1 + 1)
    # x_G a_g = x_B b1, x_B a_b = x_G b2  ->  x_B (a_b - b1 a_g^{-1} b2) = 0
    m = a_b - b1 @ np.linalg.solve(a_g, b2)
    # left null vector of m
    w, v = np.linalg.eig(m.T)
    xb = np.real(v[:, np.argmin(np.abs(w))])
    xg = xb @ b1 @ np.linalg.inv(a_g)
    one = np.ones(2)
    norm = xg @ s_minus @ one + xb @ s_plus @ one
    xg, xb = xg / norm, xb / norm
    rep = xg @ sum(alpha**j * mp(dm, j) for j in range(k1 + 1)) @ one
    rep += xb @ sum((1 - beta**j) * mp(dp, j) for j in range(1, k2 + 1)) @ one if k2 else 0.0
    return float(rep)


def mutant_reputation_per_opportunity(chi, lam, theta, phi_c, phi_d, k1, k2, alpha, beta):
    """Time average over donation opportunities of the unsampled chain
    (behaviour advances every opportunity, the observer updates w.p. theta)."""
    tp, tm, sigma = record_matrices(k1, k2, alpha, beta)
    kern = behaviour_kernel(chi, lam)
    nl = tp.shape[0]
    upd = [(1 - theta) * np.eye(nl) + theta * (ph * tp + (1 - ph) * tm) for ph in (phi_c, phi_d)]
    m = np.zeros((2 * nl, 2 * nl))
    for a in range(2):
        for b in range(2):
            m[a * nl:(a + 1) * nl, b * nl:(b + 1) * nl] = kern[a, b] * upd[b]
    pi = stationary(m)
    return float(pi[:nl] @ sigma + pi[nl:] @ sigma)


def chord_reputation(chi, phi_c, phi_d, k1, k2, alpha, beta):
    """lam_t -> 1 limit: chi R(Phi_C) + (1-chi) R(Phi_D)."""
    return chi * float(reputation_map(phi_c, alpha, beta, k1, k2)) + \
        (1 - chi) * float(reputation_map(phi_d, alpha, beta, k1, k2))


def invasion_payoff(chi, r_x, r_r, bc):
    """Lemma S1: Lambda_X = r_R - chi + (b/c)(r_X - r_R)."""
    return r_r - chi + bc * (r_x - r_r)


class Resident:
    """Convenience wrapper binding a resident state and its record."""

    def __init__(self, norm='SJ', k1=4, k2=3, alpha=1.0, beta=1.0, e1=0.02, e2=0.02, bc=5.0):
        st = resident_state(norm, k1, k2, alpha, beta, e1, e2)
        if st is None:
            raise ValueError('no strictly stable resident root')
        self.__dict__.update(st)
        self.bc = bc
        self.tp, self.tm, self.sigma = record_matrices(k1, k2, alpha, beta)
        self.nl = self.tp.shape[0]

    def R(self, u):
        return float(reputation_map(u, self.alpha, self.beta, self.k1, self.k2))

    def u_of_chi(self, chi):
        return self.Phi_D + chi * self.DeltaPhi

    def rho(self, chi, lam_t, phi=None):
        pc, pd = (self.Phi_C, self.Phi_D) if phi is None else phi
        kern = behaviour_kernel(chi, lam_t)
        m = augmented_matrix(kern, (pc, pd), self.tp, self.tm)
        pi = stationary(m)
        return float(pi[:self.nl] @ self.sigma + pi[self.nl:] @ self.sigma)

    def rho_iid(self, chi):
        return self.R(self.u_of_chi(chi))

    def payoff(self, chi, r_x, bc=None):
        return invasion_payoff(chi, r_x, self.r_R, self.bc if bc is None else bc)

    def odisc(self, delta, bc=None):
        """O-DISC(delta) via Lemma S1: chi = (1-delta) r_R."""
        chi = (1 - delta) * self.r_R
        rx = self.rho_iid(chi)
        return chi, rx, self.payoff(chi, rx, bc)

    def rho_batch(self, chis, lams, phi=None):
        """Vectorised rho over arrays of (chi, lam_t)."""
        pc, pd = (self.Phi_C, self.Phi_D) if phi is None else phi
        chis = np.asarray(chis, float).ravel()
        lams = np.asarray(lams, float).ravel()
        nl = self.nl
        n = 2 * nl
        up = [pc * self.tp + (1 - pc) * self.tm, pd * self.tp + (1 - pd) * self.tm]
        pi_c = chis
        k = np.empty((chis.size, 2, 2))
        k[:, 0, 0] = pi_c + lams * (1 - pi_c)
        k[:, 0, 1] = (1 - pi_c) * (1 - lams)
        k[:, 1, 0] = pi_c * (1 - lams)
        k[:, 1, 1] = (1 - pi_c) + lams * pi_c
        m = np.zeros((chis.size, n, n))
        for a in range(2):
            for b in range(2):
                m[:, a * nl:(a + 1) * nl, b * nl:(b + 1) * nl] = k[:, a, b, None, None] * up[b][None]
        a_mat = np.transpose(m, (0, 2, 1)) - np.eye(n)[None]
        a_mat[:, -1, :] = 1.0
        rhs = np.zeros((chis.size, n))
        rhs[:, -1] = 1.0
        pi = np.linalg.solve(a_mat, rhs[..., None])[..., 0]
        sig = np.r_[self.sigma, self.sigma]
        return pi @ sig


# ----------------------------------------------------------------------------
# Closed form for Markov (binary) assessment inputs
# ----------------------------------------------------------------------------
def markov_input_map(s, q, alpha, beta, k1, k2):
    """Stationary image probability of a record whose assessments form a binary
    Markov chain with P(+|+) = s and P(-|-) = q (Proposition in SN 4.6).

    Reduces to reputation_map(u) for s = u, q = 1-u."""
    s = np.asarray(s, float)
    q = np.asarray(q, float)
    warn = sum(alpha**m * q**(m - 1) for m in range(1, k1 + 1)) if k1 else 0.0
    rec = sum((1 - beta**n) * s**(n - 1) for n in range(1, k2 + 1)) if k2 else 0.0
    num = (1 - q) * (s**k2 * (1 + (1 - s) * warn) + (1 - s) * q**k1 * rec)
    den = (2 - s - q) * (s**k2 + q**k1 - s**k2 * q**k1)
    return num / den


def effective_assessment_correlation(chi, lam_t, phi_c, phi_d):
    """First-order map from the hidden action correlation to the correlation of
    the assessment sequence: eps = lam_t chi(1-chi) DeltaPhi^2 / (u(1-u))."""
    u = phi_d + chi * (phi_c - phi_d)
    return lam_t * chi * (1 - chi) * (phi_c - phi_d)**2 / (u * (1 - u)), u

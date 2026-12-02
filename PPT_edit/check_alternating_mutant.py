"""Invasion payoff of an every-other-round alternator against a DISC resident (slide 33, Q4).

Under solitary observation each action is seen by one random observer, so the alternator acts
like an unconditional mutant with chi = 1/2 (Lemma S5). O-DISC with omission probability delta
has chi = (1 - delta) * r_R. Payoff advantage (Eq. S64): Lambda = r_R - chi + (b/c)(R(u_X) - r_R),
with the direct-reset reputation map R of Eq. S22. Reference parameters: b/c = 5, e1 = e2 = 0.02, beta = 1.
Reproduces the paper's O-DISC invasion window 0 < delta < 0.365 for SJ (4,3) at alpha = 1.
"""
import numpy as np

e1 = e2 = 0.02
bc = 5.0
eps = (1 - e1) * (1 - e2) + e1 * e2
# P(C|G), P(D|G), P(C|B), P(D|B) for each norm (Supplementary Table S1)
P = {'SC': (eps, e2, eps, e2), 'SH': (eps, e2, e2, e2),
     'SJ': (eps, e2, 1 - eps, 1 - e2), 'SS': (eps, e2, 1 - e2, 1 - e2)}


def rmap(u, k1, k2, a, b):
    v = 1 - u
    Z = v**k1 + u**k2 - v**k1 * u**k2
    SW = sum((a * v)**m for m in range(k1 + 1))
    SS = sum(u**n * (1 - b**n) for n in range(1, k2 + 1))
    return (u**(k2 + 1) * SW + v**(k1 + 1) * SS) / Z


def phis(r, norm):
    CG, DG, CB, DB = P[norm]
    return r * CG + (1 - r) * CB, r * DG + (1 - r) * DB


def resident(norm, k1, k2, a, b):
    """Homogeneous DISC reputation relaxed from all-good records."""
    r = 1.0
    for _ in range(200000):
        pc, pd = phis(r, norm)
        rn = rmap(r * pc + (1 - r) * pd, k1, k2, a, b)
        if abs(rn - r) < 1e-15:
            break
        r = rn
    return r


def invasion_payoff(chi, norm, k1, k2, a, b, r):
    pc, pd = phis(r, norm)
    return r - chi + bc * (rmap(chi * pc + (1 - chi) * pd, k1, k2, a, b) - r)


if __name__ == '__main__':
    norm, k1, k2 = 'SJ', 4, 3
    for a in (1.0, 0.8):
        r = resident(norm, k1, k2, a, 1.0)
        chis = np.linspace(0, r, 20001)
        lam = np.array([invasion_payoff(c, norm, k1, k2, a, 1.0, r) for c in chis])
        deltas = 1 - chis / r
        inv = deltas[(lam > 1e-12) & (deltas > 1e-9)]
        window = '(%.3f, %.3f)' % (inv.min(), inv.max()) if inv.size else 'none'
        print('SJ (4,3), alpha = %.1f: r_R = %.7f, Lambda(alternator) = %.2f, '
              'Lambda(O-DISC, delta = 0.5) = %.2f, O-DISC invasion window in delta: %s'
              % (a, r, invasion_payoff(0.5, norm, k1, k2, a, 1.0, r),
                 invasion_payoff(0.5 * r, norm, k1, k2, a, 1.0, r), window))

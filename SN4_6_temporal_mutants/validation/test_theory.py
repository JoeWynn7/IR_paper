"""Consistency checks of the SN 4.6 theory module. Run: python validation/test_theory.py

Checks
1. Resident roots reproduce the verified Figure 5 values.
2. lam_t = 0 reproduces Lemma S1 (iid mutant, rX = R(uX)) for every norm.
3. Three independent computations of the mutant reputation agree:
   observation-epoch augmented chain, block-matrix formula, per-opportunity chain.
4. Sampled kernel: sum_g theta(1-theta)^(g-1) P^g equals Pi + lambda_theta (I - Pi).
5. Closed-form Markov-input map: exact for error-free emissions, reduces to R(u).
6. First-order equivalence hidden Markov -> binary Markov input (error O(lam_t^2)).
7. Without inertia (k1=k2=0, or alpha=beta=0) temporal structure has no effect.
8. Error-free bound rX <= 1 - (1-alpha)(1-chi) for random chains and theta.
9. Continuous-time (scaled) limit: Poisson observations of a CTMC give lambda = 1/(1+kappa).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'code'))
import tcm  # noqa: E402

rng = np.random.default_rng(20261201)
out = {}

# 1
r1 = tcm.Resident('SJ', 4, 3, 1.0, 1.0)
r8 = tcm.Resident('SJ', 4, 3, 0.8, 1.0)
assert abs(r1.r_R - 0.9999996) < 1e-7 and abs(r8.r_R - 0.986509) < 1e-6
# delta_c of O-DISC at alpha = 1 (Fig. 5: 0.365299)
from scipy.optimize import brentq  # noqa: E402
dc = brentq(lambda d: r1.odisc(d)[2], 0.2, 0.5, xtol=1e-12)
assert abs(dc - 0.365299) < 1e-6
out['resident'] = dict(r_alpha1=r1.r_R, r_alpha08=r8.r_R, delta_c_alpha1=dc)

# 2, 3
err2 = err3 = 0.0
for norm in ('SC', 'SH', 'SJ', 'SS'):
    k1, k2 = tcm.SELECTED_DEPTHS[norm]
    for alpha in (1.0, 0.8, 0.5):
        st = tcm.resident_state(norm, k1, k2, alpha, 1.0)
        if st is None:
            continue
        R = tcm.Resident(norm, k1, k2, alpha, 1.0)
        for chi in rng.uniform(0.01, 0.99, 5):
            err2 = max(err2, abs(R.rho(chi, 0.0) - R.rho_iid(chi)))
            for _ in range(3):
                lam = rng.uniform(float(tcm.lambda_min(chi)), 0.999)
                th = rng.choice([1.0, rng.uniform(0.001, 1.0)])
                lt = float(tcm.lambda_theta(lam, th))
                a = R.rho(chi, lt)
                b = tcm.mutant_reputation_block(chi, lt, R.Phi_C, R.Phi_D, k1, k2, alpha, 1.0)
                c = tcm.mutant_reputation_per_opportunity(chi, lam, th, R.Phi_C, R.Phi_D, k1, k2, alpha, 1.0)
                err3 = max(err3, abs(a - b), abs(a - c))
assert err2 < 1e-12 and err3 < 1e-10
out['iid_recovery_max_error'] = err2
out['three_methods_max_error'] = err3

# 4
err4 = 0.0
for _ in range(20):
    chi = rng.uniform(0.05, 0.95)
    lam = rng.uniform(float(tcm.lambda_min(chi)), 0.99)
    th = rng.uniform(0.01, 1.0)
    P = tcm.behaviour_kernel(chi, lam)
    acc = np.zeros((2, 2))
    Pg = np.eye(2)
    for g in range(1, 20000):
        Pg = Pg @ P
        acc += th * (1 - th)**(g - 1) * Pg
    err4 = max(err4, np.abs(acc - tcm.behaviour_kernel(chi, float(tcm.lambda_theta(lam, th)))).max())
assert err4 < 1e-10
out['sampled_kernel_max_error'] = err4

# 5
err5 = 0.0
for (k1, k2) in ((2, 0), (3, 0), (4, 3), (1, 2), (1, 1), (0, 2)):
    for _ in range(5):
        al, be = rng.uniform(0, 1, 2)
        chi = rng.uniform(0.05, 0.95)
        lam = rng.uniform(float(tcm.lambda_min(chi)) * 0.98, 0.98)
        a, b = tcm.switching_probabilities(chi, lam)
        exact = tcm.mutant_reputation(chi, lam, 1.0, 0.0, k1, k2, al, be)
        closed = float(tcm.markov_input_map(1 - a, 1 - b, al, be, k1, k2))
        u = rng.uniform(0.02, 0.98)
        err5 = max(err5, abs(exact - closed),
                   abs(float(tcm.markov_input_map(u, 1 - u, al, be, k1, k2)) - float(tcm.reputation_map(u, al, be, k1, k2))))
assert err5 < 1e-10
out['markov_input_closed_form_max_error'] = err5

# 6
ratios = []
for chi in (0.3, 0.5, 0.9, r8.r_R):
    for lt in (1e-2, 1e-3):
        eps, u = tcm.effective_assessment_correlation(chi, lt, r8.Phi_C, r8.Phi_D)
        s, q = u + eps * (1 - u), (1 - u) + eps * u
        d_aug = r8.rho(chi, lt) - r8.rho_iid(chi)
        d_lin = float(tcm.markov_input_map(s, q, 0.8, 1.0, 4, 3)) - r8.rho_iid(chi)
        ratios.append(abs(d_aug - d_lin) / lt**2)
assert max(ratios) < 1.0
out['first_order_equivalence_max_residual_over_lam2'] = max(ratios)

# 7
err7 = 0.0
for norm in ('SC', 'SJ'):
    for (k1, k2, al, be) in ((0, 0, 0.0, 0.0), (4, 3, 0.0, 0.0), (2, 2, 0.0, 0.0)):
        st = tcm.resident_state(norm, k1, k2, al, be)
        for chi in (0.2, 0.5, 0.8):
            for lt in (float(tcm.lambda_min(chi)), -0.1, 0.5, 0.95):
                rho = tcm.mutant_reputation(chi, lt, st['Phi_C'], st['Phi_D'], k1, k2, al, be)
                err7 = max(err7, abs(rho - (st['Phi_D'] + chi * st['DeltaPhi'])))
assert err7 < 1e-12
out['no_inertia_no_temporal_effect_max_error'] = err7

# 8
worst = -1.0
for (k1, k2) in ((1, 0), (2, 0), (3, 0), (4, 3), (1, 2), (1, 1), (3, 5)):
    for _ in range(40):
        al, be = rng.uniform(0, 1, 2)
        chi = rng.uniform(0.02, 0.98)
        lam = rng.uniform(float(tcm.lambda_min(chi)) * 0.999, 0.999)
        th = rng.choice([1.0, rng.uniform(0.001, 1.0)])
        rho = tcm.mutant_reputation(chi, float(tcm.lambda_theta(lam, th)), 1.0, 0.0, k1, k2, al, be)
        worst = max(worst, rho - (1 - (1 - al) * (1 - chi)))
assert worst <= 1e-12
out['error_free_bound_max_excess'] = worst

# 9
from scipy.linalg import expm  # noqa: E402
err9 = 0.0
for kappa in (0.1, 1.0, 5.0):
    chi = 0.3
    Q = kappa * (tcm.behaviour_kernel(chi, 0.0) - np.eye(2))
    # E[exp(Q G)], G ~ Exp(1)  ->  (I - Q)^{-1}
    grid = np.linspace(0, 60, 6001)
    vals = np.array([np.exp(-g) * expm(Q * g) for g in grid])
    acc = np.trapezoid(vals, grid, axis=0)          # numerical E[exp(Q G)]
    target = tcm.behaviour_kernel(chi, 1 / (1 + kappa))
    assert np.abs(np.linalg.inv(np.eye(2) - Q) - target).max() < 1e-12
    err9 = max(err9, np.abs(acc - target).max())
assert err9 < 1e-4
out['ctmc_poisson_kernel_max_error'] = err9

print(json.dumps(out, indent=2))
Path(__file__).with_name('test_theory_output.json').write_text(json.dumps(out, indent=2))
print('All theory checks passed.')

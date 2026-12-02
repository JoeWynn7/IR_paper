"""Exact verification of the stepwise reputation map (Supplementary Section 2.4) against its Markov chain.

Checks (all depth pairs 0 <= k1, k2 <= KMAX):
  1. Stationary distribution. For both rules, the exact rational stationary distribution of T(u) = u T+ + v T-
     equals the closed-form weights (direct reset: Eq. S5; stepwise: A_m, B_n of Eq. S29) at 2K+3 distinct
     rational u. Each side is a ratio of polynomials of degree <= K+1 (closed form: homogeneous of degree K+1;
     chain: matrix-tree theorem with K+1 edges per spanning tree), so agreement at 2K+3 points proves the identity.
     The map identity for all (alpha, beta) follows because R = pi . sigma is linear in sigma.
  2. Flux representation (Eqs. S27-S28) and the printed map (Eq. S30) with rational alpha, beta.
  3. Mean passage times: closed forms equal the linear first-passage solution, and 1/J = E[G->B] + E[B->G].
  4. Equivalence: the two rules have identical transition tables iff k1 <= 1 and k2 <= 1.
  5. Duality 1 - R(u; a, b, k1, k2) = R(1 - u; b, a, k2, k1) (exact).
  6. Slopes at the end points: R'(1) = 1 - alpha (k1 >= 1) and R'(0) = 1 - beta (k2 >= 1) for both rules (symbolic).
  7. Instantaneous updating: R(u) = u identically iff (k1,k2) = (0,0), or k1, k2 <= 1 with alpha = 0 when k1 = 1
     and beta = 0 when k2 = 1; for the stepwise rule with max(k1,k2) >= 2 no (alpha, beta) gives R(u) = u.
  8. Leading-order behaviour near u = 1 and u = 0 at full strengths (symbolic series), compared between rules.
  9. Coupling: the stepwise record never reverses later than the reset record on the same input sequence
     (passage times ordered), with equality of the chains iff depth <= 1.
Results are written to validation/stepwise_map_checks.json.
"""
import json, os, sys, itertools
from fractions import Fraction
import numpy as np
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'code'))
import rules

KMAX = 10
SYM_KMAX = 6
report = {}


def rational_points(n):
    # distinct rationals in (0, 1), avoiding 1/2-only symmetric sets
    pts = []
    q = 2
    while len(pts) < n:
        for p in range(1, q):
            f = Fraction(p, q)
            if f not in pts:
                pts.append(f)
            if len(pts) >= n:
                break
        q += 1
    return pts


# 1. stationary distribution identity -------------------------------------------------------
n_checked = 0
for rule in rules.RULES:
    for k1, k2 in itertools.product(range(KMAX + 1), repeat=2):
        K = k1 + k2
        for u in rational_points(2 * K + 3):
            exact = rules.exact_stationary(u, k1, k2, rule)
            closed = rules.exact_closed_form(u, k1, k2, rule)
            assert exact == closed, (rule, k1, k2, u)
            n_checked += 1
report['stationary_identity'] = dict(passed=True, depth_pairs_per_rule=(KMAX + 1) ** 2, rational_points_checked=n_checked,
                                     note='exact equality of rational stationary distributions at 2K+3 points per pair')

# 2. flux representation and printed map ------------------------------------------------------
for k1, k2 in itertools.product(range(7), repeat=2):
    for u in (Fraction(1, 3), Fraction(1, 2), Fraction(7, 9)):
        v = 1 - u
        Jinv = sum((k1 + 1 - j) * (u / v) ** j for j in range(k1 + 1)) / v + \
               sum((k2 + 1 - j) * (v / u) ** j for j in range(k2 + 1)) / u
        J = 1 / Jinv
        piW = [J / v * sum((u / v) ** j for j in range(k1 - m + 1)) for m in range(k1 + 1)]
        piS = [J / u * sum((v / u) ** j for j in range(k2 - n + 1)) for n in range(k2 + 1)]
        exact = rules.exact_stationary(u, k1, k2, 'stepwise')
        assert piW + piS == exact, (k1, k2, u)
        # flux balances (Eq. S27)
        for m in range(k1):
            assert v * exact[m] - u * exact[m + 1] == J
        B = k1 + 1
        for n in range(k2):
            assert u * exact[B + n] - v * exact[B + n + 1] == J
        assert v * exact[k1] == J and u * exact[B + k2] == J
        for a, b in ((Fraction(1), Fraction(1)), (Fraction(4, 5), Fraction(1)), (Fraction(1, 3), Fraction(2, 7)), (Fraction(0), Fraction(0))):
            A = [u ** (k2 + 1) * sum(u ** j * v ** (k1 - j) for j in range(k1 - m + 1)) for m in range(k1 + 1)]
            Bn = [v ** (k1 + 1) * sum(v ** j * u ** (k2 - j) for j in range(k2 - n + 1)) for n in range(k2 + 1)]
            printed = (sum(a ** m * A[m] for m in range(k1 + 1)) + sum((1 - b ** n) * Bn[n] for n in range(1, k2 + 1))) / (sum(A) + sum(Bn))
            sig = [Fraction(1)] + [a ** m for m in range(1, k1 + 1)] + [Fraction(0)] + [1 - b ** n for n in range(1, k2 + 1)]
            assert printed == sum(s * p for s, p in zip(sig, exact))
report['flux_representation_and_printed_map'] = dict(passed=True, depths='0..6', note='Eqs. S27, S28, S30 exact')

# 3. passage times --------------------------------------------------------------------------
worst = 0.0
for rule in rules.RULES:
    for k1, k2 in itertools.product(range(9), repeat=2):
        for u in (0.05, 0.3, 0.5, 0.71, 0.96):
            u = float(Fraction(u).limit_denominator(10 ** 12))
            closed = rules.passage_times(u, k1, k2, rule)
            linear = rules.passage_times_linear(u, k1, k2, rule)
            worst = max(worst, max(abs(c - l) / l for c, l in zip(closed, linear)))
            if rule == 'stepwise':
                # renewal: 1/J = E[G->B] + E[B->G]; full-strength map = time fraction in good standing
                r_full = rules.response(u, k1, k2, 1.0, 1.0, 'stepwise')
                assert abs(r_full - closed[0] / sum(closed)) < 1e-12
            else:
                r_full = rules.response(u, k1, k2, 1.0, 1.0, 'reset')
                assert abs(r_full - closed[0] / sum(closed)) < 1e-12
assert worst < 1e-9
report['passage_times'] = dict(passed=True, max_relative_difference=worst,
                               note='closed forms vs linear first-passage equations; full-strength map = E[G->B]/(E[G->B]+E[B->G])')

# 4. equivalence of the chains -----------------------------------------------------------------
same = []
for k1, k2 in itertools.product(range(KMAX + 1), repeat=2):
    p1, m1 = rules.transitions(k1, k2, 'reset')
    p2, m2 = rules.transitions(k1, k2, 'stepwise')
    identical = bool(np.array_equal(p1, p2) and np.array_equal(m1, m2))
    assert identical == (k1 <= 1 and k2 <= 1), (k1, k2)
    if identical:
        same.append((k1, k2))
    # warning-path (recovery-path) transitions coincide iff k1 <= 1 (k2 <= 1)
    B = k1 + 1
    assert bool(np.array_equal(p1[:B], p2[:B])) == (k1 <= 1)
    assert bool(np.array_equal(m1[B:], m2[B:])) == (k2 <= 1)
report['equivalence'] = dict(passed=True, identical_chains=same,
                             note='chains (not only maps) identical iff k1<=1 and k2<=1; warning (recovery) path identical iff k1<=1 (k2<=1)')

# 5. duality ----------------------------------------------------------------------------------
def exact_map(u, k1, k2, a, b, rule):
    pi = rules.exact_stationary(u, k1, k2, rule)
    sig = [Fraction(1)] + [a ** m for m in range(1, k1 + 1)] + [Fraction(0)] + [1 - b ** n for n in range(1, k2 + 1)]
    return sum(s * p for s, p in zip(sig, pi))

for rule in rules.RULES:
    for k1, k2 in itertools.product(range(6), repeat=2):
        for u in (Fraction(1, 5), Fraction(3, 7), Fraction(5, 6)):
            for a, b in ((Fraction(1), Fraction(1)), (Fraction(3, 4), Fraction(1, 3)), (Fraction(0), Fraction(1, 2))):
                assert 1 - exact_map(u, k1, k2, a, b, rule) == exact_map(1 - u, k2, k1, b, a, rule)
report['duality'] = dict(passed=True, note='1-R(u;a,b,k1,k2) = R(1-u;b,a,k2,k1), exact, both rules, depths 0..5')

# 6-8. symbolic slopes, instantaneous limits and end-point series -----------------------------------------
u, a, b = sp.symbols('u alpha beta', positive=True)
v = 1 - u


def sym_map(k1, k2, rule, alpha=a, beta=b):
    w = [sum(u ** p * v ** q for p, q in mon) for mon in rules.monomials(k1, k2, rule)]
    sig = [1] + [alpha ** m for m in range(1, k1 + 1)] + [0] + [1 - beta ** n for n in range(1, k2 + 1)]
    return sp.together(sum(s * x for s, x in zip(sig, w)) / sum(w))

slopes, instantaneous, series = [], [], []
for k1, k2 in itertools.product(range(SYM_KMAX + 1), repeat=2):
    for rule in rules.RULES:
        R = sym_map(k1, k2, rule)
        d1 = sp.simplify(sp.diff(R, u).subs(u, 1))
        d0 = sp.simplify(sp.diff(R, u).subs(u, 0))
        if k1 >= 1:
            assert sp.simplify(d1 - (1 - a)) == 0, (rule, k1, k2, d1)
        if k2 >= 1:
            assert sp.simplify(d0 - (1 - b)) == 0, (rule, k1, k2, d0)
        slopes.append(dict(rule=rule, k1=k1, k2=k2, R_prime_1=str(d1), R_prime_0=str(d0)))
        # instantaneous updating: forced strengths (slopes) then test R == u
        a0 = 0 if k1 >= 1 else a
        b0 = 0 if k2 >= 1 else b
        diff = sp.simplify(sp.together(sym_map(k1, k2, rule, a0, b0) - u))
        is_inst = diff == 0
        expected = (k1 <= 1 and k2 <= 1) if rule == 'stepwise' else True
        assert bool(is_inst) == expected, (rule, k1, k2, diff)
        instantaneous.append(dict(rule=rule, k1=k1, k2=k2, alpha_forced=str(a0), beta_forced=str(b0),
                                  reproduces_instantaneous=bool(is_inst),
                                  R_at_half=str(sp.nsimplify(sym_map(k1, k2, rule, a0, b0).subs({u: sp.Rational(1, 2), a: sp.Rational(1, 2), b: sp.Rational(1, 2)})))))
        # end-point behaviour at full strengths: 1 - R(1-x) and R(x) as x -> 0
        if k1 + k2 <= 8:
            x = sp.symbols('x', positive=True)
            Rf = sym_map(k1, k2, rule, 1, 1)
            top = sp.series(sp.simplify(1 - Rf.subs(u, 1 - x)), x, 0, k1 + 3).removeO()
            bot = sp.series(sp.simplify(Rf.subs(u, x)), x, 0, k2 + 3).removeO()
            series.append(dict(rule=rule, k1=k1, k2=k2,
                               bad_near_u1_leading=str(sp.Poly(top, x).coeff_monomial(x ** (k1 + 1))),
                               bad_near_u1_next=str(sp.Poly(top, x).coeff_monomial(x ** (k1 + 2))),
                               good_near_u0_leading=str(sp.Poly(bot, x).coeff_monomial(x ** (k2 + 1))),
                               good_near_u0_next=str(sp.Poly(bot, x).coeff_monomial(x ** (k2 + 2)))))
# leading-order coefficients coincide between rules; next order differs once a path has depth >= 2
lead_same = all(s1['bad_near_u1_leading'] == s2['bad_near_u1_leading'] and s1['good_near_u0_leading'] == s2['good_near_u0_leading']
                for s1 in series for s2 in series if s1['rule'] == 'reset' and s2['rule'] == 'stepwise'
                and (s1['k1'], s1['k2']) == (s2['k1'], s2['k2']))
assert lead_same
report['endpoint_slopes'] = dict(passed=True, depths=f'0..{SYM_KMAX}', note="R'(1)=1-alpha (k1>=1), R'(0)=1-beta (k2>=1), both rules")
report['instantaneous_updating'] = dict(passed=True, depths=f'0..{SYM_KMAX}', cases=instantaneous,
                                        note='stepwise reproduces R(u)=u only for k1,k2<=1 with the forced strengths')
report['endpoint_series_full_strength'] = dict(passed=True, leading_order_identical_between_rules=lead_same, cases=series)

# 9. ordering of passage times (coupling) ---------------------------------------------------------------
order_ok = True
for k1, k2 in itertools.product(range(9), repeat=2):
    for uu in np.linspace(0.02, 0.98, 49):
        r_gb, r_bg = rules.passage_times(uu, k1, k2, 'reset')
        s_gb, s_bg = rules.passage_times(uu, k1, k2, 'stepwise')
        ok = (s_gb <= r_gb * (1 + 1e-12)) and (s_bg <= r_bg * (1 + 1e-12))
        if k1 <= 1:
            ok &= abs(s_gb - r_gb) <= 1e-9 * r_gb
        else:
            ok &= s_gb < r_gb
        if k2 <= 1:
            ok &= abs(s_bg - r_bg) <= 1e-9 * r_bg
        else:
            ok &= s_bg < r_bg
        order_ok &= bool(ok)
assert order_ok
report['passage_time_ordering'] = dict(passed=True, note='E_step[G->B] <= E_reset[G->B] and E_step[B->G] <= E_reset[B->G], strict iff the path has depth >= 2')

with open(os.path.join(HERE, 'stepwise_map_checks.json'), 'w') as fh:
    json.dump(report, fh, indent=1)
print('all checks passed:', ', '.join(report))

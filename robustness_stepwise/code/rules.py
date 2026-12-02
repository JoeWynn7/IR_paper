"""Inertial reputation records under two updating rules.

State order (both rules): G, W_1..W_k1, B, S_1..S_k2  (indices 0, 1..k1, k1+1, k1+2..k1+k2+1).

rule = 'reset'    : main model (Supplementary Table S2). A supporting assessment returns a warning state to G
                    and a recovery state to B.
rule = 'stepwise' : alternative implementation (Supplementary Section 2.4). A supporting assessment moves the
                    record one step back along its path: W_m -> W_{m-1} after a positive assessment and
                    S_n -> S_{n-1} after a negative one (W_0 = G, S_0 = B).

Everything else (advancing transitions, image probabilities sigma) is identical in the two rules.

The module provides
  * transition tables and matrices T(u) = u T+ + v T-,
  * the exact stationary distribution of T(u) in rational arithmetic (fractions.Fraction),
  * the closed-form stationary weights of both rules (Eq. S5 for reset, Eq. S29 for stepwise),
  * vectorised reputation maps R(u), bad-image mass 1 - R(u) and the analytic derivative R'(u),
  * mean passage times G -> B and B -> G.
"""
from fractions import Fraction
import numpy as np

RULES = ('reset', 'stepwise')


# ----------------------------------------------------------------------------- transitions
def transitions(k1, k2, rule='reset'):
    """Successor of each state after a positive (plus) and a negative (minus) assessment."""
    if rule not in RULES:
        raise ValueError(rule)
    if k1 < 0 or k2 < 0 or int(k1) != k1 or int(k2) != k2:
        raise ValueError('depths must be non-negative integers')
    n = k1 + k2 + 2
    B = k1 + 1
    plus = np.empty(n, dtype=np.int64)
    minus = np.empty(n, dtype=np.int64)
    plus[0] = 0                                   # G stays G after a positive assessment
    minus[0] = 1 if k1 > 0 else B                 # G -> W_1 (or B without a warning path)
    for m in range(1, k1 + 1):
        minus[m] = m + 1 if m < k1 else B         # contrary evidence advances the warning path
        plus[m] = 0 if rule == 'reset' else m - 1  # supporting evidence: reset to G / one step back
    minus[B] = B                                  # B stays B after a negative assessment
    plus[B] = B + 1 if k2 > 0 else 0              # B -> S_1 (or G without a recovery path)
    for j in range(1, k2 + 1):
        s = B + j
        plus[s] = s + 1 if j < k2 else 0          # contrary evidence advances the recovery path
        minus[s] = B if rule == 'reset' else s - 1  # supporting evidence: reset to B / one step back
    return plus, minus


def sigma(k1, k2, alpha=1.0, beta=1.0):
    """Probability that a record in each state yields a good image (Eq. S4)."""
    return np.r_[1.0, [alpha ** m for m in range(1, k1 + 1)], 0.0, [1.0 - beta ** n for n in range(1, k2 + 1)]]


def transition_matrix(u, k1, k2, rule='reset'):
    plus, minus = transitions(k1, k2, rule)
    n = len(plus)
    T = np.zeros((n, n))
    T[np.arange(n), plus] += u
    T[np.arange(n), minus] += 1.0 - u
    return T


# ----------------------------------------------------------------------------- exact stationary distribution
def exact_stationary(u, k1, k2, rule='reset'):
    """Stationary distribution of T(u) in exact rational arithmetic (u a Fraction in (0, 1)).
    Solves pi (T - I) = 0 with sum(pi) = 1 by Gaussian elimination over the rationals."""
    u = Fraction(u)
    v = 1 - u
    plus, minus = transitions(k1, k2, rule)
    n = len(plus)
    # Build the linear system A x = b with A = (T - I)^T, last equation replaced by normalisation.
    T = [[Fraction(0)] * n for _ in range(n)]
    for i in range(n):
        T[i][int(plus[i])] += u
        T[i][int(minus[i])] += v
    A = [[T[j][i] - (1 if i == j else 0) for j in range(n)] for i in range(n)]
    b = [Fraction(0)] * n
    A[-1] = [Fraction(1)] * n
    b[-1] = Fraction(1)
    for col in range(n):
        piv = next(r for r in range(col, n) if A[r][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        b[col], b[piv] = b[piv], b[col]
        for r in range(n):
            if r != col and A[r][col] != 0:
                f = A[r][col] / A[col][col]
                A[r] = [a - f * c for a, c in zip(A[r], A[col])]
                b[r] = b[r] - f * b[col]
    return [b[i] / A[i][i] for i in range(n)]


# ----------------------------------------------------------------------------- closed-form weights
def monomials(k1, k2, rule='reset'):
    """Unnormalised stationary weight of every state as a list of monomials u^a v^b (unit coefficients).
    reset    : pi_G ~ u^{k2+1}, pi_Wm ~ u^{k2+1} v^m, pi_B ~ v^{k1+1}, pi_Sn ~ v^{k1+1} u^n          (Eq. S5)
    stepwise : A_m = u^{k2+1} sum_{j=0}^{k1-m} u^j v^{k1-j},  B_n = v^{k1+1} sum_{j=0}^{k2-n} v^j u^{k2-j} (Eq. S29)"""
    out = []
    if rule == 'reset':
        out += [[(k2 + 1, m)] for m in range(k1 + 1)]
        out += [[(n, k1 + 1)] for n in range(k2 + 1)]
    else:
        out += [[(k2 + 1 + j, k1 - j) for j in range(k1 - m + 1)] for m in range(k1 + 1)]
        out += [[(k2 - j, k1 + 1 + j) for j in range(k2 - n + 1)] for n in range(k2 + 1)]
    return out


def exact_closed_form(u, k1, k2, rule='reset'):
    u = Fraction(u)
    v = 1 - u
    w = [sum(u ** a * v ** b for a, b in mon) for mon in monomials(k1, k2, rule)]
    Z = sum(w)
    return [x / Z for x in w]


def weights(u, k1, k2, rule='reset'):
    """Vectorised unnormalised weights (n_states x len(u)) and their u-derivatives."""
    u = np.clip(np.atleast_1d(np.asarray(u, float)), 0.0, 1.0)
    v = 1.0 - u
    W, dW = [], []
    for mon in monomials(k1, k2, rule):
        w = np.zeros_like(u)
        dw = np.zeros_like(u)
        for a, b in mon:
            w += u ** a * v ** b
            # d/du u^a v^b = a u^{a-1} v^b - b u^a v^{b-1}
            if a:
                dw += a * u ** (a - 1) * v ** b
            if b:
                dw -= b * u ** a * v ** (b - 1)
        W.append(w)
        dW.append(dw)
    return np.array(W), np.array(dW)


def stationary(u, k1, k2, rule='reset'):
    W, _ = weights(u, k1, k2, rule)
    return W / W.sum(0)


def response(u, k1, k2, alpha=1.0, beta=1.0, rule='reset'):
    """Reputation map R(u) (rule='reset': Eq. S6; rule='stepwise': Eq. S30)."""
    scalar = np.ndim(u) == 0
    W, _ = weights(u, k1, k2, rule)
    s = sigma(k1, k2, alpha, beta)[:, None]
    r = (s * W).sum(0) / W.sum(0)
    return float(r[0]) if scalar else r


def bad_mass(u, k1, k2, alpha=1.0, beta=1.0, rule='reset'):
    """1 - R(u) computed from the bad-image weights (no cancellation near R = 1)."""
    scalar = np.ndim(u) == 0
    W, _ = weights(u, k1, k2, rule)
    s = sigma(k1, k2, alpha, beta)[:, None]
    b = ((1.0 - s) * W).sum(0) / W.sum(0)
    return float(b[0]) if scalar else b


def response_and_derivative(u, k1, k2, alpha=1.0, beta=1.0, rule='reset'):
    """R(u) and the analytic derivative R'(u) = (sum s_i w_i' - R sum w_i') / sum w_i."""
    scalar = np.ndim(u) == 0
    W, dW = weights(u, k1, k2, rule)
    s = sigma(k1, k2, alpha, beta)[:, None]
    Z = W.sum(0)
    r = (s * W).sum(0) / Z
    d = ((s * dW).sum(0) - r * dW.sum(0)) / Z
    if scalar:
        return float(r[0]), float(d[0])
    return r, d


# ----------------------------------------------------------------------------- passage times
def passage_times(u, k1, k2, rule='reset'):
    """Mean numbers of assessments to move G -> B and B -> G for IID input u in (0,1)."""
    u = float(u)
    v = 1.0 - u
    if rule == 'reset':
        gb = (1 - v ** (k1 + 1)) / (u * v ** (k1 + 1))
        bg = (1 - u ** (k2 + 1)) / (v * u ** (k2 + 1))
    else:
        gb = sum((k1 + 1 - j) * (u / v) ** j for j in range(k1 + 1)) / v
        bg = sum((k2 + 1 - j) * (v / u) ** j for j in range(k2 + 1)) / u
    return gb, bg


def passage_times_linear(u, k1, k2, rule='reset'):
    """Same quantities from the linear first-passage equations of the chain (independent check),
    solved exactly over the rationals (u is converted to a Fraction)."""
    u = Fraction(u).limit_denominator(10 ** 12)
    v = 1 - u
    plus, minus = transitions(k1, k2, rule)
    n = len(plus)
    B = k1 + 1
    out = []
    for target, start in ((B, 0), (0, B)):
        idx = [i for i in range(n) if i != target]
        pos = {s: c for c, s in enumerate(idx)}
        m = len(idx)
        # t_i = 1 + u t_{plus(i)} + v t_{minus(i)}, with t_target = 0
        A = [[Fraction(0)] * m for _ in range(m)]
        rhs = [Fraction(1)] * m
        for s in idx:
            r = pos[s]
            A[r][r] += 1
            for succ, p in ((int(plus[s]), u), (int(minus[s]), v)):
                if succ != target:
                    A[r][pos[succ]] -= p
        for col in range(m):
            piv = next(r for r in range(col, m) if A[r][col] != 0)
            A[col], A[piv] = A[piv], A[col]
            rhs[col], rhs[piv] = rhs[piv], rhs[col]
            for r in range(m):
                if r != col and A[r][col] != 0:
                    f = A[r][col] / A[col][col]
                    A[r] = [x - f * y for x, y in zip(A[r], A[col])]
                    rhs[r] -= f * rhs[col]
        out.append(float(rhs[pos[start]] / A[pos[start]][pos[start]]))
    return tuple(out)

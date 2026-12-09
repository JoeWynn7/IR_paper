"""
Finite-population agent-based model of indirect reciprocity with inertial
reputation records (direct-reset rule), for validating Fig. 3 of
"Indirect reciprocity with asymmetric reputational inertia".

Two timescales, as in the manuscript (Methods, "Strategy evolution") and as in
Hilbe et al. (2018, PNAS, SI Sec. 2.2) and Schmid et al. (2023, Nat. Commun.):

1. Reputation dynamics at a FIXED strategy composition n = (n_ALLC, n_ALLD,
   n_DISC). Every DISC individual holds a latent record of every individual
   (itself included); all records start in G ("all-good"), the event rules are
   those of Supplementary Note 6, and after a burn-in the expected payoffs of
   the three strategies are time-averaged. Each composition is simulated
   independently from all-good, so the payoffs are those of the stationary
   reputation process at that composition (strict separation of timescales).

2. Strategy dynamics: a pairwise-comparison (Fermi) process on the space of
   compositions (Hilbe et al. 2018, SI Eq. [20]) with the composition payoffs
   of step 1. Payoffs of a composition are computed once and cached.

Strategy codes: 0 = ALLC, 1 = ALLD, 2 = DISC (manuscript order).
Record states: 0 = G, 1..k1 = W_1..W_k1, k1+1 = B, k1+2..k1+k2+1 = S_1..S_k2.
"""

import numpy as np
from numba import njit

ALLC, ALLD, DISC = 0, 1, 2
STRATEGY_NAMES = ("ALLC", "ALLD", "DISC")
NORM_PQ = {"SC": (1.0, 0.0), "SH": (0.0, 0.0), "SJ": (0.0, 1.0), "SS": (1.0, 1.0)}


# ----------------------------------------------------------------------------
# Inertial record: transitions (direct reset on both paths) and image table
# ----------------------------------------------------------------------------
def build_record_tables(k1, k2, alpha, beta):
    """Transition tables after a positive / negative assessment and sigma.

    Supplementary Table S2 (direct reset): evidence against the established
    standing advances the record along its path; evidence supporting it
    returns the record directly to G or B. k1 = 0 or k2 = 0 removes the path.
    sigma(l) is the probability that a consultation of state l yields a good
    image (Eq. 6 / S6): 1 for G, alpha^m for W_m, 0 for B, 1 - beta^n for S_n.
    """
    if k1 < 0 or k2 < 0:
        raise ValueError("k1 and k2 must be non-negative")
    n_states = k1 + k2 + 2
    G, B = 0, k1 + 1
    W = lambda m: m            # m = 1..k1
    S = lambda n: B + n        # n = 1..k2

    pos = np.empty(n_states, dtype=np.int64)
    neg = np.empty(n_states, dtype=np.int64)
    sig = np.empty(n_states, dtype=np.float64)

    pos[G] = G
    neg[G] = W(1) if k1 >= 1 else B
    sig[G] = 1.0
    for m in range(1, k1 + 1):
        pos[W(m)] = G
        neg[W(m)] = W(m + 1) if m < k1 else B
        sig[W(m)] = alpha ** m
    pos[B] = S(1) if k2 >= 1 else G
    neg[B] = B
    sig[B] = 0.0
    for n in range(1, k2 + 1):
        pos[S(n)] = S(n + 1) if n < k2 else G
        neg[S(n)] = B
        sig[S(n)] = 1.0 - beta ** n
    return pos, neg, sig


def strategies_from_composition(n_allc, n_alld, n_disc):
    return np.concatenate([np.full(n_allc, ALLC, np.int64),
                           np.full(n_alld, ALLD, np.int64),
                           np.full(n_disc, DISC, np.int64)])


# ----------------------------------------------------------------------------
# Reputation dynamics at fixed composition (numba)
# ----------------------------------------------------------------------------
@njit(cache=True)
def _event(L, strat, disc_idx, pos, neg, sig, p, q, e1, e2):
    """One event of Supplementary Note 6."""
    N = strat.shape[0]
    nd = disc_idx.shape[0]
    # 1. donor, recipient (distinct), observer from the DISC individuals
    d = np.random.randint(N)
    r = np.random.randint(N - 1)
    if r >= d:
        r += 1
    o = disc_idx[np.random.randint(nd)]
    # 2. intended action; a DISC donor samples an image of the recipient
    s = strat[d]
    if s == ALLC:
        intend_c = True
    elif s == ALLD:
        intend_c = False
    else:
        intend_c = np.random.random() < sig[L[d, r]]
    # 3. implementation error (intended C becomes D)
    act_c = intend_c and (np.random.random() >= e1)
    # 4. observer samples its own image of the recipient (independent draw)
    good_rec = np.random.random() < sig[L[o, r]]
    if act_c:
        nu = 1.0 if good_rec else p
    else:
        nu = 0.0 if good_rec else q
    positive = np.random.random() < nu
    if np.random.random() < e2:
        positive = not positive
    # 5. update the observer's record of the donor
    if positive:
        L[o, d] = pos[L[o, d]]
    else:
        L[o, d] = neg[L[o, d]]


@njit(cache=True)
def _expected_payoffs(L, strat, sig, e1, b, c, out_pay, out_rep):
    """Strategy-mean expected payoffs and mean images at the current records.

    Individual i helps j (i != j) with probability chi_ij = 1-e1 (ALLC),
    0 (ALLD) or (1-e1) sigma(L[i,j]) (DISC); payoff
    pi_i = [b sum_{j!=i} chi_ji - c sum_{j!=i} chi_ij] / (N-1).
    out_rep[I] = mean of sigma(L[o,j]) over DISC observers o and type-I
    targets j (o = j included, as in Supplementary Note 6.2).
    """
    N = strat.shape[0]
    recv = np.zeros(N)
    give = np.zeros(N)
    rep_sum = np.zeros(3)
    rep_cnt = np.zeros(3)
    for i in range(N):
        si = strat[i]
        for j in range(N):
            if si == DISC:
                g = sig[L[i, j]]
                rep_sum[strat[j]] += g
                rep_cnt[strat[j]] += 1.0
            if i == j:
                continue
            if si == ALLC:
                x = 1.0 - e1
            elif si == ALLD:
                x = 0.0
            else:
                x = (1.0 - e1) * sig[L[i, j]]
            give[i] += x
            recv[j] += x
    pay_sum = np.zeros(3)
    cnt = np.zeros(3)
    for i in range(N):
        pay_sum[strat[i]] += (b * recv[i] - c * give[i]) / (N - 1)
        cnt[strat[i]] += 1.0
    for k in range(3):
        out_pay[k] = pay_sum[k] / cnt[k] if cnt[k] > 0 else np.nan
        out_rep[k] = rep_sum[k] / rep_cnt[k] if rep_cnt[k] > 0 else np.nan


@njit(cache=True)
def _run_reputation(strat, pos, neg, sig, p, q, e1, e2, b, c,
                    burnin_sweeps, sample_sweeps, seed):
    """All-good start, burn-in, then one payoff sample per sweep.

    One sweep = n_DISC * N events, i.e. each record is updated once on
    average. Returns per-sweep strategy payoffs and mean images, each of
    shape (sample_sweeps, 3).
    """
    np.random.seed(seed)
    N = strat.shape[0]
    nd = 0
    for i in range(N):
        if strat[i] == DISC:
            nd += 1
    disc_idx = np.empty(nd, np.int64)
    k = 0
    for i in range(N):
        if strat[i] == DISC:
            disc_idx[k] = i
            k += 1
    pay = np.full((sample_sweeps, 3), np.nan)
    rep = np.full((sample_sweeps, 3), np.nan)
    L = np.zeros((N, N), np.int64)          # all records start in G
    if nd == 0:
        # no record is ever consulted: payoffs follow from the strategies alone
        tp = np.empty(3)
        tr = np.empty(3)
        _expected_payoffs(L, strat, sig, e1, b, c, tp, tr)
        for t in range(sample_sweeps):
            pay[t, :] = tp
        return pay, rep
    sweep = nd * N
    for _ in range(burnin_sweeps * sweep):
        _event(L, strat, disc_idx, pos, neg, sig, p, q, e1, e2)
    tp = np.empty(3)
    tr = np.empty(3)
    for t in range(sample_sweeps):
        for _ in range(sweep):
            _event(L, strat, disc_idx, pos, neg, sig, p, q, e1, e2)
        _expected_payoffs(L, strat, sig, e1, b, c, tp, tr)
        pay[t, :] = tp
        rep[t, :] = tr
    return pay, rep


class ReputationModel:
    """Reputation dynamics and composition payoffs for one condition."""

    def __init__(self, norm, k1, k2, alpha=1.0, beta=1.0, N=100, b=5.0, c=1.0,
                 e1=0.02, e2=0.02, burnin_sweeps=100, sample_sweeps=300,
                 base_seed=20261208):
        self.norm = norm
        self.p, self.q = NORM_PQ[norm]
        self.k1, self.k2, self.alpha, self.beta = k1, k2, alpha, beta
        self.N, self.b, self.c, self.e1, self.e2 = N, b, c, e1, e2
        self.burnin_sweeps, self.sample_sweeps = burnin_sweeps, sample_sweeps
        self.base_seed = base_seed
        self.pos, self.neg, self.sig = build_record_tables(k1, k2, alpha, beta)
        self.cache = {}

    def _seed(self, n, rep):
        return int((self.base_seed * 1_000_003 + n[0] * 10007 + n[1] * 101 + n[2]
                    + rep * 7_919_993) % 2_147_483_647)

    def simulate(self, n, replicate=0, burnin_sweeps=None, sample_sweeps=None):
        """Per-sweep payoffs and images at composition n = (n_ALLC, n_ALLD, n_DISC)."""
        n = tuple(int(x) for x in n)
        if sum(n) != self.N:
            raise ValueError("composition does not sum to N")
        strat = strategies_from_composition(*n)
        return _run_reputation(strat, self.pos, self.neg, self.sig, self.p, self.q,
                               self.e1, self.e2, self.b, self.c,
                               int(burnin_sweeps or self.burnin_sweeps),
                               int(sample_sweeps or self.sample_sweeps),
                               self._seed(n, replicate))

    def payoffs(self, n):
        """Time-averaged strategy payoffs at n (computed once, then cached)."""
        n = tuple(int(x) for x in n)
        if n not in self.cache:
            pay, rep = self.simulate(n)
            self.cache[n] = (np.nanmean(pay, axis=0) if np.isfinite(pay).any() else pay[0],
                             np.nanmean(rep, axis=0) if np.isfinite(rep).any() else rep[0])
        return self.cache[n][0]


# ----------------------------------------------------------------------------
# Strategy dynamics: pairwise comparison on compositions
# ----------------------------------------------------------------------------
def fermi(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -700, 700)))


def switch_probability(dpi, omega, rule, dpi_max):
    """Probability that a learner adopts the role model's strategy.

    rule="local": 1/2 + omega*dpi/(2*dpi_max), the local update process
        (Traulsen, Claussen & Hauert 2005, Phys. Rev. Lett. 95, 238701); its
        deterministic limit N -> infinity is the replicator equation of the
        main text, dx_i/dt = x_i (Pi_i - mean Pi), up to a constant time scale.
        dpi_max = (1-e1)(b+c) bounds |dpi|, so the probability lies in [0, 1]
        for 0 < omega <= 1.
    rule="fermi": 1/(1+exp[-omega dpi]); its deterministic limit is
        dx_i/dt = sum_j x_i x_j tanh(omega (Pi_i - Pi_j)/2), which has the same
        equilibria as the replicator equation but a different flow unless
        omega is small.
    """
    if rule == "local":
        return 0.5 + omega * dpi / (2.0 * dpi_max)
    if rule == "fermi":
        return fermi(omega * dpi)
    raise ValueError("rule must be 'local' or 'fermi'")


def evolve(model, n0, omega=1.0, max_updates=2_000_000, stop_when_alld_extinct=True,
           seed=0, rule="local", stop_at_edge=False):
    """One trajectory of the pairwise-comparison process (mutation rate 0).

    In each update a learner of strategy i (prob. n_i/N) meets a role model of
    strategy j among the other N-1 individuals (prob. n_j/(N-1)) and switches
    with probability switch_probability(pi_j - pi_i), with the composition
    payoffs of `model`. Updates in which nothing changes are skipped with a
    geometric holding time, so `update` counts all elementary updates.
    Stops at fixation, when ALLD goes extinct (optional; afterwards the
    population moves only along the nearly neutral ALLC-DISC edge), or after
    `max_updates` updates. With stop_at_edge=True it stops as soon as any
    strategy is extinct (the population is then confined to an edge).
    """
    rng = np.random.default_rng(seed)
    N = model.N
    dpi_max = (1 - model.e1) * (model.b + model.c)
    n = np.array(n0, dtype=int)
    t = 0
    rows = [(t, *n)]
    reason = "max_updates"
    while True:
        present = np.flatnonzero(n > 0)
        if len(present) == 1:
            reason = "fixation"
            break
        if stop_when_alld_extinct and n[ALLD] == 0:
            reason = "ALLD_extinct"
            break
        if stop_at_edge and len(present) == 2:
            reason = ["ALLC", "ALLD", "DISC"][int(np.flatnonzero(n == 0)[0])] + "_extinct"
            break
        pi = model.payoffs(n)
        moves, rates = [], []
        for i in present:
            for j in present:
                if i == j:
                    continue
                moves.append((i, j))
                rates.append(n[i] / N * n[j] / (N - 1)
                             * switch_probability(pi[j] - pi[i], omega, rule, dpi_max))
        rates = np.array(rates)
        total = rates.sum()
        if total <= 0:
            reason = "frozen"
            break
        t += rng.geometric(min(total, 1.0))
        if t > max_updates:
            break
        i, j = moves[rng.choice(len(moves), p=rates / total)]
        n[i] -= 1
        n[j] += 1
        rows.append((t, *n))
    return np.array(rows), reason


# ----------------------------------------------------------------------------
# Mean-field reference (Methods): stationary reputations from all-good
# ----------------------------------------------------------------------------
def reputation_map(u, k1, k2, alpha=1.0, beta=1.0):
    """Eq. (7): stationary probability of a good image for input u."""
    u = np.asarray(u, dtype=float)
    v = 1.0 - u
    num = u ** (k2 + 1) * sum((alpha * v) ** m for m in range(k1 + 1))
    num = num + v ** (k1 + 1) * sum(u ** n * (1 - beta ** n) for n in range(1, k2 + 1))
    den = v ** k1 + u ** k2 - v ** k1 * u ** k2
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.where(u <= 0, 0.0, np.where(u >= 1, 1.0, num / den))
    return out


def meanfield_reputations(f, norm, k1, k2, alpha=1.0, beta=1.0, e1=0.02, e2=0.02,
                          tol=1e-13, max_iter=500000):
    """Stationary (r_ALLC, r_ALLD, r_DISC) at frequencies f, relaxed from r = 1."""
    p, q = NORM_PQ[norm]
    PCG = e2 + (1 - 2 * e2) * (1 - e1)
    PDG = e2
    PCB = e2 + (1 - 2 * e2) * ((1 - e1) * p + e1 * q)
    PDB = e2 + (1 - 2 * e2) * q
    f = np.asarray(f, dtype=float)
    r = np.ones(3)
    dt = 0.25
    for _ in range(max_iter):
        rb = f @ r
        hGG = f @ r ** 2
        hGB = f @ (r * (1 - r))
        hBB = 1 - hGG - 2 * hGB
        u = np.array([rb * PCG + (1 - rb) * PCB,
                      rb * PDG + (1 - rb) * PDB,
                      hGG * PCG + hGB * (PCB + PDG) + hBB * PDB])
        rhs = reputation_map(u, k1, k2, alpha, beta) - r
        r = r + dt * rhs
        if np.max(np.abs(rhs)) < tol:
            break
    return r


def meanfield_payoffs(n, model, finite_N=True):
    """Mean-field strategy payoffs at composition n.

    finite_N=False: Eq. (10) of the Methods (infinite population).
    finite_N=True: same stationary reputations, but each individual interacts
    only with the other N-1 individuals, as in the agent-based model.
    """
    N = model.N
    n = np.asarray(n, dtype=float)
    r = meanfield_reputations(n / N, model.norm, model.k1, model.k2, model.alpha,
                              model.beta, model.e1, model.e2)
    b, c, e1 = model.b, model.c, model.e1
    pay = np.empty(3)
    for I in range(3):
        if finite_N:
            others = n.copy()
            others[I] -= 1
            recv = (others[ALLC] + others[DISC] * r[I]) / (N - 1)
            chi = [1.0, 0.0, (others @ r) / (N - 1)][I]
        else:
            fr = n / N
            recv = fr[ALLC] + fr[DISC] * r[I]
            chi = [1.0, 0.0, fr @ r][I]
        pay[I] = (1 - e1) * (b * recv - c * chi)
    return pay, r


# ----------------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------------
@njit(cache=True)
def _iid_record(pos, neg, sig, u, steps, seed):
    """Time-average of sigma(state) for a record fed i.i.d. inputs (P(+) = u)."""
    np.random.seed(seed)
    s = 0
    acc = 0.0
    for _ in range(steps):
        s = pos[s] if np.random.random() < u else neg[s]
        acc += sig[s]
    return acc / steps


def iid_record_average(k1, k2, alpha, beta, u, steps=2_000_000, seed=1):
    pos, neg, sig = build_record_tables(k1, k2, alpha, beta)
    return _iid_record(pos, neg, sig, float(u), int(steps), int(seed))


class MeanFieldPayoffs:
    """Mean-field composition payoffs, for the same finite-N strategy chain.

    payoffs(n) returns the infinite-population payoffs of the Methods (Eq. 10)
    at frequencies n/N, with stationary reputations relaxed from all-good.
    Running `evolve` with this object and with a ReputationModel of the same
    parameters separates the effect of simulated reputations from demographic
    noise in the strategy dynamics.
    """

    def __init__(self, norm, k1, k2, alpha=1.0, beta=1.0, N=100, b=5.0, c=1.0,
                 e1=0.02, e2=0.02):
        self.norm, self.k1, self.k2, self.alpha, self.beta = norm, k1, k2, alpha, beta
        self.N, self.b, self.c, self.e1, self.e2 = N, b, c, e1, e2
        self.cache = {}

    def payoffs(self, n):
        n = tuple(int(x) for x in n)
        if n not in self.cache:
            pay, r = meanfield_payoffs(n, self, finite_N=False)
            self.cache[n] = (pay, r)
        return self.cache[n][0]

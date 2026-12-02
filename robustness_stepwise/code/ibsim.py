"""Individual-based simulations of private reputations at fixed strategy composition, for both updating rules.

The event kernel, the statistics and the seeding are copied unchanged from
../../verified/figure2_ed1/Extended_Data_Figure1.ipynb (functions _binary_draw, _accumulate_statistics,
_simulate_replicate and simulate_task). The only change is that the transition tables are built by
rules.transitions(k1, k2, rule), so that rule='stepwise' replaces the direct-reset successors of the warning and
recovery states (W_m -> W_{m-1} after a positive, S_n -> S_{n-1} after a negative assessment). With rule='reset'
the tables equal the verified ones, and runs with the same seed reproduce the verified replicate rows exactly.
Seeds depend on (base seed, norm, k1, k2, replicate) only, so the two rules use common random numbers.
"""
import os, sys
from typing import Tuple
import numpy as np
from numba import njit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rules

NORMS = {'SC': (1., 0.), 'SH': (0., 0.), 'SJ': (0., 1.), 'SS': (1., 1.)}
METRICS = ['g_DISC', 'g_ALLC', 'g_ALLD', 'disagreement_DISC', 'disagreement_ALLC', 'disagreement_ALLD',
           'warning_fraction', 'suspicious_fraction']
CFG = dict(N=150, repetitions=30, sweeps=1000, burnin=800, interval=5, base_seed=20260918, e1=.02, e2=.02,
           alpha=1., beta=1., k_min=0, k_max=6)


def tables(k1, k2, rule):
    plus, minus = rules.transitions(k1, k2, rule)
    return plus.astype(np.int16), minus.astype(np.int16)


def readout(k1, k2, alpha=1.0, beta=1.0):
    return np.array([1.0, *[alpha ** m for m in range(1, k1 + 1)], 0.0, *[1 - beta ** m for m in range(1, k2 + 1)]])


@njit(cache=False, nogil=True)
def _binary_draw(probability: float) -> int:
    return 1 if np.random.random() < probability else 0


@njit(cache=False, nogil=True)
def _accumulate_statistics(latent, sigma, n_disc, n_allc, k1, accumulator):
    population_size = latent.shape[1]
    starts = (0, n_disc, n_disc + n_allc)
    ends = (n_disc, n_disc + n_allc, population_size)
    for group in range(3):
        sum_target_goodness = 0.0
        sum_target_disagreement = 0.0
        n_targets = ends[group] - starts[group]
        for target in range(starts[group], ends[group]):
            sum_s = 0.0
            sum_s2 = 0.0
            for observer in range(n_disc):
                value = sigma[latent[observer, target]]
                sum_s += value
                sum_s2 += value * value
            sum_target_goodness += sum_s / n_disc
            numerator = (n_disc - 1.0) * sum_s - (sum_s * sum_s - sum_s2)
            denominator = 0.5 * n_disc * (n_disc - 1.0)
            sum_target_disagreement += numerator / denominator
        accumulator[group] += sum_target_goodness / n_targets
        accumulator[3 + group] += sum_target_disagreement / n_targets
    b_index = k1 + 1
    warning_count = 0
    suspicious_count = 0
    for observer in range(latent.shape[0]):
        for target in range(latent.shape[1]):
            state = latent[observer, target]
            if 1 <= state < b_index:
                warning_count += 1
            elif state > b_index:
                suspicious_count += 1
    n_records = latent.shape[0] * latent.shape[1]
    accumulator[6] += warning_count / n_records
    accumulator[7] += suspicious_count / n_records


@njit(cache=False, nogil=True)
def _simulate_replicate(n_disc, n_allc, n_alld, p_norm, q_norm, e1, e2, k1, sigma, positive, negative,
                        total_events, burnin_events, interval_events, use_seed, seed):
    if use_seed:
        np.random.seed(seed)
    population_size = n_disc + n_allc + n_alld
    latent = np.zeros((n_disc, population_size), dtype=np.int16)
    accumulator = np.zeros(8, dtype=np.float64)
    n_samples = 0
    samples = np.zeros((1 + (total_events - burnin_events) // interval_events, 8))
    next_sample = burnin_events
    for event in range(total_events):
        donor = np.random.randint(0, population_size)
        recipient = np.random.randint(0, population_size - 1)
        if recipient >= donor:
            recipient += 1
        observer = np.random.randint(0, n_disc)
        if donor < n_disc:
            intended_cooperation = _binary_draw(sigma[latent[donor, recipient]])
        elif donor < n_disc + n_allc:
            intended_cooperation = 1
        else:
            intended_cooperation = 0
        realized_cooperation = intended_cooperation
        if intended_cooperation == 1 and np.random.random() < e1:
            realized_cooperation = 0
        recipient_good = _binary_draw(sigma[latent[observer, recipient]])
        if realized_cooperation == 1:
            positive_probability = 1.0 if recipient_good == 1 else p_norm
        else:
            positive_probability = 0.0 if recipient_good == 1 else q_norm
        recorded_positive = _binary_draw(positive_probability)
        if np.random.random() < e2:
            recorded_positive = 1 - recorded_positive
        current = latent[observer, donor]
        latent[observer, donor] = positive[current] if recorded_positive == 1 else negative[current]
        completed_events = event + 1
        if completed_events >= next_sample:
            before = accumulator.copy()
            _accumulate_statistics(latent, sigma, n_disc, n_allc, k1, accumulator)
            samples[n_samples] = accumulator - before
            n_samples += 1
            next_sample += interval_events
    if n_samples > 0:
        accumulator /= n_samples
    return (accumulator, n_samples, samples[:n_samples], latent)


def seed_for(norm, k1, k2, replicate, base_seed=CFG['base_seed']):
    return int(np.random.SeedSequence([base_seed, list(NORMS).index(norm), k1, k2, replicate]).generate_state(1)[0])


def simulate(norm, k1, k2, replicate, rule='reset', sweeps=None, burnin=None, cfg=CFG, alpha=None, beta=None,
             counts=None, seed=None):
    """One replicate of the recognition protocol (Extended Data Fig. 1), returns the row of metrics.
    counts = (n_DISC, n_ALLC, n_ALLD); default equal thirds of cfg['N']."""
    sweeps = cfg['sweeps'] if sweeps is None else sweeps
    burnin = int(0.8 * sweeps) if burnin is None else burnin
    alpha = cfg['alpha'] if alpha is None else alpha
    beta = cfg['beta'] if beta is None else beta
    if counts is None:
        n = cfg['N'] // 3
        counts = (n, n, n)
    n_disc, n_allc, n_alld = counts
    N = sum(counts)
    events_per_sweep = n_disc * N
    seed = seed_for(norm, k1, k2, replicate, cfg['base_seed']) if seed is None else seed
    positive, negative = tables(k1, k2, rule)
    weights = readout(k1, k2, alpha, beta)
    values, n_samples, trace, latent = _simulate_replicate(
        n_disc, n_allc, n_alld, *NORMS[norm], cfg['e1'], cfg['e2'], k1, weights, positive, negative,
        sweeps * events_per_sweep, burnin * events_per_sweep, cfg['interval'] * events_per_sweep, True, seed)
    separation = 0.5 * (trace[:, 0] + trace[:, 1]) - trace[:, 2]
    if n_disc == n_allc == n_alld:
        disagreement = trace[:, 3:6].mean(axis=1)          # verified expression (equal strategy counts)
    else:
        disagreement = (n_disc * trace[:, 3] + n_allc * trace[:, 4] + n_alld * trace[:, 5]) / N
    half = n_samples // 2
    row = dict(rule=rule, norm=norm, k1=k1, k2=k2, alpha=alpha, beta=beta, N=N, n_DISC=n_disc, n_ALLC=n_allc,
               n_ALLD=n_alld, seed=seed, replicate=replicate, n_samples=n_samples,
               **dict(zip(METRICS, map(float, values))),
               separation=float(separation.mean()), disagreement=float(disagreement.mean()),
               separation_half_drift=float(separation[half:].mean() - separation[:half].mean()),
               disagreement_half_drift=float(disagreement[half:].mean() - disagreement[:half].mean()),
               sweep_count=sweeps, burnin=burnin, interval=cfg['interval'])
    return row, trace, latent


def summarize(rows, rng_seed=2026091801, n_boot=2000):
    """Condition-level means, standard errors and percentile-bootstrap intervals (verified protocol)."""
    import pandas as pd
    raw = pd.DataFrame(rows)
    rng = np.random.default_rng(rng_seed)
    out = []
    keys = sorted({(r, n, int(a), int(b)) for r, n, a, b in raw[['rule', 'norm', 'k1', 'k2']].itertuples(index=False)})
    for rule, norm, k1, k2 in keys:
        g = raw[(raw.rule == rule) & (raw.norm == norm) & (raw.k1 == k1) & (raw.k2 == k2)].sort_values('replicate')
        boot = rng.integers(0, len(g), (n_boot, len(g)))
        s = dict(rule=rule, norm=norm, k1=k1, k2=k2, K=k1 + k2, repetitions=len(g), sweep_count=int(g.sweep_count.iloc[0]),
                 burnin=int(g.burnin.iloc[0]))
        for metric in METRICS + ['separation', 'disagreement', 'separation_half_drift', 'disagreement_half_drift']:
            v = g[metric].to_numpy(float)
            bm = v[boot].mean(axis=1)
            s[metric] = float(v.mean())
            s[metric + '_se'] = float(v.std(ddof=1) / np.sqrt(len(v)))
            s[metric + '_lo'], s[metric + '_hi'] = map(float, np.quantile(bm, [0.025, 0.975]))
        s['convergence_flag'] = bool(all(s[m + '_lo'] > -0.01 and s[m + '_hi'] < 0.01
                                         for m in ['separation_half_drift', 'disagreement_half_drift']))
        out.append(s)
    return pd.DataFrame(out)


def choose(peers, min_separation=0.8, max_disagreement=0.1, conservative=False):
    """Selection rule of the main text: smallest K, then larger Delta g, smaller d, k1, k2 (converged only)."""
    q = [r for r in peers if r['convergence_flag'] and
         (r['separation_lo'] if conservative else r['separation']) >= min_separation and
         (r['disagreement_hi'] if conservative else r['disagreement']) <= max_disagreement]
    if not q:
        return None
    return min(q, key=lambda r: (r['K'], -r['separation'], r['disagreement'], r['k1'], r['k2']))

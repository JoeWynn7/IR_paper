"""Finite-population recognition simulator (Fig. 2 / Extended Data Fig. 1), with a stepwise option.

The simulation functions are copied verbatim from cell 4 of verified/figure2_ed1/Extended_Data_Figure1.ipynb.
Added here: build_stepwise_transitions (a supporting assessment undoes one accumulated step) and the argument
`update` of replicate(). With update='direct', replicate() reproduces simulate_task of the verified notebook
(same seeds, same schedule); with update='stepwise' only the transition tables change, and the seed gets one
extra entry so that the two updates use independent random streams.
"""
from typing import Tuple
import numpy as np
from numba import njit

NORMS = {'SC': (1., 0.), 'SH': (0., 0.), 'SJ': (0., 1.), 'SS': (1., 1.)}
BASE_SEED = 20260918

def build_direct_reset_transitions(k1: int, k2: int) -> Tuple[np.ndarray, np.ndarray]:
    """Build positive/negative transition tables, allowing depth zero."""
    if k1 < 0 or k2 < 0:
        raise ValueError('k1 and k2 must be non-negative.')
    b_index = k1 + 1
    n_states = k1 + k2 + 2
    positive = np.empty(n_states, dtype=np.int16)
    negative = np.empty(n_states, dtype=np.int16)
    positive[0] = 0
    negative[0] = 1 if k1 > 0 else b_index
    for m in range(1, k1 + 1):
        positive[m] = 0
        negative[m] = m + 1 if m < k1 else b_index
    positive[b_index] = b_index + 1 if k2 > 0 else 0
    negative[b_index] = b_index
    for n in range(1, k2 + 1):
        state = b_index + n
        positive[state] = state + 1 if n < k2 else 0
        negative[state] = b_index
    return (positive, negative)

def build_stepwise_transitions(k1: int, k2: int) -> Tuple[np.ndarray, np.ndarray]:
    """Stepwise updating: negative W_m -> W_{m+1} (B after W_k1), positive W_m -> W_{m-1};
    positive S_n -> S_{n+1} (G after S_k2), negative S_n -> S_{n-1}; G and B as in direct reset."""
    positive, negative = build_direct_reset_transitions(k1, k2)
    b_index = k1 + 1
    for m in range(1, k1 + 1):
        positive[m] = m - 1
    for n in range(1, k2 + 1):
        negative[b_index + n] = b_index + n - 1
    return (positive, negative)

@njit(cache=False, nogil=True)
def _binary_draw(probability: float) -> int:
    return 1 if np.random.random() < probability else 0

@njit(cache=False, nogil=True)
def _accumulate_statistics(latent: np.ndarray, sigma: np.ndarray, n_disc: int, n_allc: int, k1: int, accumulator: np.ndarray) -> None:
    """Add one instantaneous measurement to the accumulator."""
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
def _simulate_replicate(n_disc: int, n_allc: int, n_alld: int, p_norm: float, q_norm: float, e1: float, e2: float, k1: int, sigma: np.ndarray, positive: np.ndarray, negative: np.ndarray, total_events: int, burnin_events: int, interval_events: int, use_seed: bool, seed: int) -> Tuple[np.ndarray, int, np.ndarray, np.ndarray]:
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

def readout(k1, k2, alpha=1.0, beta=1.0):
    if min(k1, k2) < 0 or not 0 <= alpha <= 1 or (not 0 <= beta <= 1):
        raise ValueError('Invalid depth/readout')
    return np.array([1.0, *[alpha ** m for m in range(1, k1 + 1)], 0.0, *[1 - beta ** m for m in range(1, k2 + 1)]])

def exact_disagreement(weights):
    weights = np.asarray(weights)
    n = len(weights)
    s = weights.sum()
    ss = weights @ weights
    if n < 2:
        raise ValueError('Two distinct observers required')
    return ((n - 1) * s - s * s + ss) / (n * (n - 1) / 2)

def self_check():
    for k1, k2 in [(0, 0), (1, 1), (2, 0), (3, 0), (4, 3), (1, 2)]:
        positive, negative = build_direct_reset_transitions(k1, k2)
        assert len(positive) == len(negative) == k1 + k2 + 2
        assert np.all((positive >= 0) & (positive < len(positive)))
        assert np.all((negative >= 0) & (negative < len(negative)))
    for weights in [np.array([0.0, 1.0, 1.0]), np.array([0.1, 0.4, 0.8, 1.0])]:
        pairs = [weights[i] * (1 - weights[j]) + (1 - weights[i]) * weights[j] for i in range(len(weights)) for j in range(i + 1, len(weights))]
        assert abs(exact_disagreement(weights) - np.mean(pairs)) < 1e-14
    print('Direct-reset transitions and exact finite-observer disagreement checks passed.')

self_check()

def replicate(norm, k1, k2, rep, N=150, sweeps=1000, burnin=800, interval=5, e1=.02, e2=.02, alpha=1., beta=1.,
              update='direct'):
    """One replicate as simulate_task of the verified notebook; returns g, disagreement, separation."""
    n = N // 3
    events_per_sweep = n * N
    entropy = [BASE_SEED, list(NORMS).index(norm), k1, k2, rep] + ([1] if update == 'stepwise' else [])
    seed = int(np.random.SeedSequence(entropy).generate_state(1)[0])
    positive, negative = (build_stepwise_transitions if update == 'stepwise' else build_direct_reset_transitions)(k1, k2)
    weights = readout(k1, k2, alpha, beta)
    values, n_samples, trace, _ = _simulate_replicate(n, n, n, *NORMS[norm], e1, e2, k1, weights, positive, negative,
                                                      sweeps * events_per_sweep, burnin * events_per_sweep,
                                                      interval * events_per_sweep, True, seed)
    separation = 0.5 * (trace[:, 0] + trace[:, 1]) - trace[:, 2]
    disagreement = trace[:, 3:6].mean(axis=1)
    return dict(seed=seed, n_samples=n_samples, g_DISC=float(values[0]), g_ALLC=float(values[1]), g_ALLD=float(values[2]),
                separation=float(separation.mean()), disagreement=float(disagreement.mean()))

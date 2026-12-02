"""Individual-based simulation of private inertial records at fixed strategy composition.

The event algorithm, estimators and measurement schedule are copied from the verified Figure 2 /
Extended Data Fig. 1 notebooks (verified/figure2_ed1/Figure2.ipynb, functions build_sigma,
build_reset_transitions, _simulate_replicate and _accumulate_statistics); the only change is that the
norm parameters (p, q) may take any value in [0,1] (the original code already accepts them as
probabilities). N = 150 with 50 individuals per strategy, 1,000 sweeps, burn-in 800, sampling every
5 sweeps, all records initially G.

Usage: python ibs.py [nproc]   -> ../data/ibs_interp.csv
"""
import os, sys
import numpy as np, pandas as pd
from numba import njit
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')


def build_sigma(alpha, beta, k1, k2):
    sigma = np.empty(2 + k1 + k2)
    sigma[0] = 1.0
    for m in range(1, k1 + 1):
        sigma[m] = alpha ** m
    sigma[k1 + 1] = 0.0
    for n in range(1, k2 + 1):
        sigma[k1 + 1 + n] = 1.0 - beta ** n
    return sigma


def build_reset_transitions(k1, k2):
    n_states = 2 + k1 + k2; b = k1 + 1
    pos = np.empty(n_states, dtype=np.int16); neg = np.empty(n_states, dtype=np.int16)
    pos[0] = 0; neg[0] = 1 if k1 > 0 else b
    for m in range(1, k1 + 1):
        pos[m] = 0; neg[m] = m + 1 if m < k1 else b
    pos[b] = b + 1 if k2 > 0 else 0; neg[b] = b
    for n in range(1, k2 + 1):
        s = b + n; pos[s] = s + 1 if n < k2 else 0; neg[s] = b
    return pos, neg


@njit(cache=True)
def _accumulate(latent, sigma, n_disc, n_allc, acc):
    N = latent.shape[1]
    starts = (0, n_disc, n_disc + n_allc); ends = (n_disc, n_disc + n_allc, N)
    for g in range(3):
        sg = 0.0; sd = 0.0; nt = ends[g] - starts[g]
        for t in range(starts[g], ends[g]):
            s1 = 0.0; s2 = 0.0
            for o in range(n_disc):
                v = sigma[latent[o, t]]; s1 += v; s2 += v * v
            sg += s1 / n_disc
            sd += ((n_disc - 1.0) * s1 - (s1 * s1 - s2)) / (0.5 * n_disc * (n_disc - 1.0))
        acc[g] += sg / nt; acc[3 + g] += sd / nt


@njit(cache=True)
def _simulate(n_disc, n_allc, n_alld, p, q, e1, e2, sigma, pos, neg, total, burnin, interval, seed):
    np.random.seed(seed)
    N = n_disc + n_allc + n_alld
    latent = np.zeros((n_disc, N), dtype=np.int16)
    acc = np.zeros(6); ns = 0; nxt = burnin
    for ev in range(total):
        d = np.random.randint(0, N); r = np.random.randint(0, N - 1)
        if r >= d:
            r += 1
        o = np.random.randint(0, n_disc)
        if d < n_disc:
            ic = 1 if np.random.random() < sigma[latent[d, r]] else 0
        elif d < n_disc + n_allc:
            ic = 1
        else:
            ic = 0
        rc = ic
        if ic == 1 and np.random.random() < e1:
            rc = 0
        rg = 1 if np.random.random() < sigma[latent[o, r]] else 0
        if rc == 1:
            pp = 1.0 if rg == 1 else p
        else:
            pp = 0.0 if rg == 1 else q
        rp = 1 if np.random.random() < pp else 0
        if np.random.random() < e2:
            rp = 1 - rp
        cur = latent[o, d]
        latent[o, d] = pos[cur] if rp == 1 else neg[cur]
        if ev + 1 >= nxt:
            _accumulate(latent, sigma, n_disc, n_allc, acc); ns += 1; nxt += interval
    if ns > 0:
        acc /= ns
    return acc


def run(spec):
    p, q, k1, k2, rep = spec['p'], spec['q'], spec['k1'], spec['k2'], spec['rep']
    nD = nC = nA = 50
    sigma = build_sigma(1.0, 1.0, k1, k2); pos, neg = build_reset_transitions(k1, k2)
    n_rec = nD * (nD + nC + nA)
    seed = int(np.random.SeedSequence([20261201, int(round(p * 1000)), int(round(q * 1000)), k1, k2, rep]).generate_state(1)[0] % (2**31 - 1))
    acc = _simulate(nD, nC, nA, p, q, 0.02, 0.02, sigma, pos, neg, 1000 * n_rec, 800 * n_rec, 5 * n_rec, seed)
    gD, gC, gA = acc[0], acc[1], acc[2]
    return dict(spec, g_DISC=gD, g_ALLC=gC, g_ALLD=gA, d_DISC=acc[3], d_ALLC=acc[4], d_ALLD=acc[5],
                Dg=0.5 * (gD + gC) - gA, dbar=(acc[3] + acc[4] + acc[5]) / 3, seed=seed)


if __name__ == '__main__':
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    J = []
    for p in (0.0, 0.25, 0.5, 0.75, 1.0):
        for K in range(1, 7):
            for k1 in range(K + 1):
                for rep in range(reps):
                    J.append(dict(p=p, q=1.0, k1=k1, k2=K - k1, K=K, rep=rep))
    with Pool(nproc) as pool:
        rows = pool.map(run, J, chunksize=4)
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'ibs_interp.csv'), index=False)
    print('ibs done', len(rows))

"""Analysis 1: norm-specific assessment patterns and their diagnosticity.

Outputs (../data):
  a1_fixed_environments.csv   assessment probabilities, causes of misleading assessments and likelihood
                              ratios for ALLC/DISC/ALLD in identical reputation environments
  a1_base_rate.csv            the same along a family of perfectly discriminating environments with a
                              varying fraction of defectors (base rate of bad standing)
  a1_stationary_equal.csv     the same in the self-consistent stationary states at equal frequencies,
                              for the four norms and every (k1,k2) with 0 <= k1,k2 <= 8
  a1_stationary_interp.csv    the same along the SJ -> SS interpolation (q = 1, p in [0,1]), K <= 8
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
DATA = os.path.join(HERE, '..', 'data')


def describe(rep, f, p, q, extra):
    A = L.assessment(p, q)
    u = L.inputs(rep, f, A)
    mis = L.misleading_sources(rep, f, p, q)
    dg = L.diagnosticity(u)
    rows = []
    for s, uu in zip(L.STRATS, u):
        row = dict(extra, p=p, q=q, strategy=s, u=uu, misleading=mis[s]['total'])
        for c in L.CAUSES:
            row[c] = mis[s][c]
        rows.append(row)
    summ = dict(extra, p=p, q=q, strategy='summary', u_ALLC=u[0], u_ALLD=u[1], u_DISC=u[2],
                rbar=float(f @ rep), hGB=float(f @ (rep * (1 - rep))))
    for grp in ('ALLC', 'DISC', 'coop'):
        for k, v in dg[grp].items():
            summ[f'{k}_{grp}'] = v
    rows.append(summ)
    return rows


def main():
    rows = []
    envs = {'ideal': (np.array([1.0, 0.0, 1.0]), L.EQUAL),
            'moderate': (np.array([0.95, 0.10, 0.90]), L.EQUAL),
            'resident': (np.array([0.99, 0.01, 0.99]), np.array([0.0005, 0.0005, 0.999]))}
    for en, (rep, f) in envs.items():
        for n, (p, q) in L.NORMS.items():
            rows += describe(rep, f, p, q, dict(environment=en, norm=n))
        for p in np.linspace(0, 1, 21):
            rows += describe(rep, f, float(p), 1.0, dict(environment=en, norm='interp_q1'))
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'a1_fixed_environments.csv'), index=False)

    # base-rate family: perfectly discriminating reputations, f_ALLD varies, ALLC:DISC = 1:1
    rows = []
    for fD in np.linspace(0.0, 0.9, 91):
        f = np.array([(1 - fD) / 2, fD, (1 - fD) / 2])
        for n, (p, q) in L.NORMS.items():
            rows += describe(np.array([1.0, 0.0, 1.0]), f, p, q, dict(environment='base_rate', norm=n, f_ALLD=fD))
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'a1_base_rate.csv'), index=False)

    # self-consistent stationary states at equal frequencies
    rows = []
    for n, (p, q) in L.NORMS.items():
        for k1 in range(9):
            for k2 in range(9):
                R, res = L.stationary(p, q, k1, k2, L.EQUAL[None, :])
                rep = R[0]
                extra = dict(environment='stationary_equal', norm=n, k1=k1, k2=k2, K=k1 + k2,
                             r_ALLC=rep[0], r_ALLD=rep[1], r_DISC=rep[2], Dr=float(L.separation(rep)),
                             dbar=float(np.sum(L.EQUAL * 2 * rep * (1 - rep))), residual=float(res[0]))
                rows += describe(rep, L.EQUAL, p, q, extra)
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'a1_stationary_equal.csv'), index=False)

    rows = []
    for p in np.round(np.linspace(0, 1, 21), 4):
        for K in range(9):
            for k1 in range(K + 1):
                k2 = K - k1
                R, res = L.stationary(float(p), 1.0, k1, k2, L.EQUAL[None, :])
                rep = R[0]
                extra = dict(environment='stationary_equal', norm='interp_q1', k1=k1, k2=k2, K=K,
                             r_ALLC=rep[0], r_ALLD=rep[1], r_DISC=rep[2], Dr=float(L.separation(rep)),
                             dbar=float(np.sum(L.EQUAL * 2 * rep * (1 - rep))), residual=float(res[0]))
                rows += describe(rep, L.EQUAL, float(p), 1.0, extra)
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'a1_stationary_interp.csv'), index=False)
    print('a1 done')


if __name__ == '__main__':
    main()

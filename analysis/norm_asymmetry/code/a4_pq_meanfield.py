"""Analysis 4: mean-field statics over the full (p,q) plane of second-order norms (21 x 21 grid) for every
allocation with K <= 8: equal-frequency separation, separation with inputs frozen at the identical ideal
environment (diagnosticity only), monostability of the homogeneous-DISC resident, the ALLD-DISC edge
threshold and fold, and norm-level descriptors (ideal-environment diagnosticity, floor of the resident
assessment probability, feedback slopes).  Output: ../data/a4_pq_meanfield.csv
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
import scans
DATA = os.path.join(HERE, '..', 'data')
RGRID = np.linspace(0, 1, 20001)


def norm_descriptors(p, q):
    A = L.assessment(p, q)
    u_ideal = L.inputs(np.array([1.0, 0.0, 1.0]), L.EQUAL, A)
    dg = L.diagnosticity(u_ideal)['coop']
    uR = L.u_resident(RGRID, A)
    return dict(Dp_ideal=dg['Dp'], Dm_ideal=dg['Dm'], u_floor=float(uR.min()), r_floor=float(RGRID[uR.argmin()]),
                PhiC_prime=A[0] - A[1], PhiD_prime=A[2] - A[3]), u_ideal


def main():
    rows = []
    grid = np.round(np.linspace(0, 1, 21), 4)
    for p in grid:
        for q in grid:
            desc, u_ideal = norm_descriptors(float(p), float(q))
            for K in range(0, 9):
                for k1 in range(K + 1):
                    k2 = K - k1
                    R, _ = L.stationary(float(p), float(q), k1, k2, L.EQUAL[None, :])
                    Rf = L.Rmap(u_ideal, k1, k2)
                    roots = L.resident_roots(float(p), float(q), k1, k2, n=4001)
                    nst = sum(1 for _, d in roots if d < 0)
                    fstar, jump, _ = scans.edge_threshold(float(p), float(q), k1, k2)
                    rows.append(dict(p=float(p), q=float(q), k1=k1, k2=k2, K=K, **desc,
                                     sep_mf=float(L.separation(R[0])),
                                     diag_only=float(0.5 * (Rf[0] + Rf[2]) - Rf[1]),
                                     r_ALLC=R[0, 0], r_ALLD=R[0, 1], r_DISC=R[0, 2],
                                     n_stable_resident=nst, edge_fstar=fstar, edge_fold=jump))
        print('p done', p, flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'a4_pq_meanfield.csv'), index=False)
    print('a4 done')


if __name__ == '__main__':
    main()

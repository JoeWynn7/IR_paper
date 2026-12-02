"""Analysis 3: compare the allocation of a fixed total depth K selected by different objectives, for
the four norms, using the manuscript's definitions.

Objectives (all at b/c = 5, e1 = e2 = 0.02, alpha = beta = 1):
  diag_only   : mean-field separation with the assessment probabilities frozen at those of the identical
                ideal environment (equal frequencies, r = (1, 0, 1)) - diagnosticity of assessments only
  sep_mf      : self-consistent mean-field separation Delta r at equal frequencies (Fig. 2 statistic)
  sep_sim     : finite-population separation Delta g (Extended Data Fig. 1, 30 runs; K <= 6 complete)
  sep_mono    : sep_mf restricted to architectures whose homogeneous-DISC resident is monostable and whose
                all-good ALLD-DISC edge branch has no fold
  coop        : mean long-run realized cooperation over 512 initial compositions (Fig. 4 table)
  basin       : cooperative basin (same runs)
  edge        : DISC-ALLD edge threshold f* (lower is better)
  protected   : pure DISC strictly resists rare ALLC and ALLD (not an optimisation target; reported)
Output: ../data/a3_objectives_4norms.csv, ../data/a3_best_allocations_4norms.csv
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
import scans
DATA = os.path.join(HERE, '..', 'data')
REPO = os.path.join(HERE, '..', '..', '..')


def main():
    sim = pd.read_csv(os.path.join(REPO, 'verified/figure2_ed1/data/extended_data_figure1/recognition_summary.csv'))
    evo = pd.read_csv(os.path.join(REPO, 'verified/figure4_ed6/data/figure4/total_depth_results.csv'))
    rows = []
    for n in L.NORM_ORDER:
        p, q = L.NORMS[n]
        A = L.assessment(p, q)
        u_ideal = L.inputs(np.array([1.0, 0.0, 1.0]), L.EQUAL, A)
        for K in range(0, 9):
            for k1 in range(K + 1):
                k2 = K - k1
                R, _ = L.stationary(p, q, k1, k2, L.EQUAL[None, :])
                Rf = L.Rmap(u_ideal, k1, k2)
                roots = L.resident_roots(p, q, k1, k2)
                nst = sum(1 for _, d in roots if d < 0)
                fstar, jump, _ = scans.edge_threshold(p, q, k1, k2)
                inv = L.resident_invasion(p, q, k1, k2)
                srow = sim[(sim.norm == n) & (sim.k1 == k1) & (sim.k2 == k2)]
                erow = evo[(evo.norm == n) & (evo.k1 == k1) & (evo.k2 == k2)]
                rows.append(dict(norm=n, k1=k1, k2=k2, K=K,
                                 diag_only=float(0.5 * (Rf[0] + Rf[2]) - Rf[1]),
                                 sep_mf=float(L.separation(R[0])),
                                 sep_sim=float(srow.separation.iloc[0]) if len(srow) else np.nan,
                                 n_stable_resident=nst, edge_fstar=fstar, edge_fold=jump,
                                 monostable=(nst == 1) and not jump,
                                 coop=float(erow.mean_cooperation.iloc[0]),
                                 basin=float(erow.cooperative_basin.iloc[0]),
                                 protected=bool(inv['protected']), RL=inv['RL'], RU=inv['RU']))
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(DATA, 'a3_objectives_4norms.csv'), index=False)
    best = []
    for n in L.NORM_ORDER:
        for K in range(1, 9):
            x = d[(d.norm == n) & (d.K == K)]
            b = dict(norm=n, K=K)
            for obj, sign in (('diag_only', 1), ('sep_mf', 1), ('sep_sim', 1), ('coop', 1), ('basin', 1), ('edge_fstar', -1)):
                y = x.dropna(subset=[obj])
                if len(y) < K + 1:
                    b[obj] = np.nan; continue
                b[obj] = int(y.loc[(sign * y[obj]).idxmax(), 'k1'])
            y = x[x.monostable]
            b['sep_mono'] = int(y.loc[y.sep_mf.idxmax(), 'k1']) if len(y) else np.nan
            best.append(b)
    best = pd.DataFrame(best)
    best.to_csv(os.path.join(DATA, 'a3_best_allocations_4norms.csv'), index=False)
    print(best.to_string())


if __name__ == '__main__':
    main()

"""Analysis 5: the Stern Judging -> Simple Standing interpolation (q = 1, p from 0 to 1).

For every p and total depth K, find the allocation preferred by each objective (manuscript definitions):
  diag_only : separation with assessments frozen at those of the identical ideal environment
  sep_mf    : self-consistent mean-field separation at equal frequencies (Fig. 2 statistic)
  sep_ff    : sep_mf among architectures whose all-good ALLD-DISC edge branch has no fold
  coop      : mean long-run realized cooperation over 512 initial compositions (Fig. 4 statistic)
  basin     : cooperative basin size
  edge      : smallest ALLD-DISC edge threshold f*
and record the tolerance share k1/K of the optimum, together with norm descriptors (ideal-environment
diagnosticity, floor of the resident assessment probability, feedback slope Phi_C').
Outputs: ../data/a5_interp_best.csv, ../data/a5_interp_switch.csv
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
DATA = os.path.join(HERE, '..', 'data')
RG = np.linspace(0, 1, 20001)


def main(scan='scan_interp.csv', q=1.0, tag='interp'):
    d = pd.read_csv(os.path.join(DATA, scan))
    d = d.drop_duplicates(['p', 'q', 'k1', 'k2'], keep='last')
    rows = []
    for p in sorted(d.p.unique()):
        A = L.assessment(p, q)
        u_ideal = L.inputs(np.array([1.0, 0.0, 1.0]), L.EQUAL, A)
        dg = L.diagnosticity(u_ideal)['coop']
        floor = float(L.u_resident(RG, A).min())
        for K in range(1, 9):
            x = d[(np.isclose(d.p, p)) & (d.K == K)].copy()
            if len(x) < K + 1:
                continue
            x['diag_only'] = [float(0.5 * (R[0] + R[2]) - R[1]) for R in (L.Rmap(u_ideal, a, b) for a, b in zip(x.k1, x.k2))]
            row = dict(p=p, q=q, K=K, Dp_ideal=dg['Dp'], Dm_ideal=dg['Dm'], u_floor=floor, PhiC_prime=A[0] - A[1])
            for obj, col, sign in (('diag_only', 'diag_only', 1), ('sep_mf', 'Dr', 1), ('coop', 'mean_cooperation', 1),
                                   ('basin', 'cooperative_basin', 1), ('edge', 'edge_fstar', -1)):
                b = x.loc[(sign * x[col]).idxmax()]
                row[f'{obj}_k1'] = int(b.k1); row[f'{obj}_value'] = float(b[col])
            y = x[(~x.edge_jump) & (x.Dr > 0.05)]
            if len(y):
                b = y.loc[y.Dr.idxmax()]; row['sep_ff_k1'] = int(b.k1); row['sep_ff_value'] = float(b.Dr)
            else:
                row['sep_ff_k1'] = np.nan; row['sep_ff_value'] = np.nan
            row['n_protected'] = int(x.protected.sum())
            row['protected_pattern'] = ''.join('1' if v else '0' for v in x.sort_values('k1').protected)
            row['n_edge_fold'] = int(x.edge_jump.sum())
            row['n_bistable'] = int(x.bistable.sum())
            rows.append(row)
    best = pd.DataFrame(rows)
    for obj in ('diag_only', 'sep_mf', 'sep_ff', 'coop', 'basin', 'edge'):
        best[f'{obj}_share'] = best[f'{obj}_k1'] / best.K
    best.to_csv(os.path.join(DATA, f'a5_{tag}_best.csv'), index=False)
    # switch points: smallest p at which the optimum puts fewer states on the warning path than on the
    # recovery path (k1 < k2), per K and objective
    sw = []
    for K in range(1, 9):
        b = best[best.K == K].sort_values('p')
        r = dict(K=K)
        for obj in ('diag_only', 'sep_mf', 'sep_ff', 'coop', 'basin', 'edge'):
            k1 = b[f'{obj}_k1'].values
            strict = k1 < (K - k1)
            r[f'{obj}_first_p_strict'] = float(b.p.values[np.argmax(strict)]) if strict.any() else np.nan
            r[f'{obj}_strict_at_p0'] = bool(strict[0]) if len(strict) else np.nan
        sw.append(r)
    pd.DataFrame(sw).to_csv(os.path.join(DATA, f'a5_{tag}_switch.csv'), index=False)
    return best, pd.DataFrame(sw)


if __name__ == '__main__':
    best, sw = main()
    pd.set_option('display.width', 250)
    print(best[['p', 'K', 'diag_only_k1', 'sep_mf_k1', 'sep_ff_k1', 'coop_k1', 'basin_k1', 'edge_k1', 'protected_pattern', 'n_edge_fold']].to_string())
    print(sw.to_string())

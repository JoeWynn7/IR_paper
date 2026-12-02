"""Q3 tables: allocation of a fixed total depth under direct-reset and stepwise updating.

Inputs : ../data/engine/summary_depth_{reset,stepwise}.csv  (scan_rules.py; 264 conditions per rule)
Outputs: ../data/q3/depth_results.csv          one row per (rule, norm, k1, k2): sampled cooperation, basin, and the
                                               pure-DISC resident and local-protection class under that rule
         ../data/q3/best_allocations.csv       best allocation at every total depth K <= 8 for both rules
         ../data/q3/plane_maxima.csv           best allocation in the plane k1, k2 <= 7
         ../data/q3/rank_agreement.csv         Spearman correlation of the two rules' planes, overlap of top sets
"""
import os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import invasion_rules as IR

ENG = os.path.join(HERE, '..', 'data', 'engine')
OUT = os.path.join(HERE, '..', 'data', 'q3')
NORMS = ['SC', 'SH', 'SJ', 'SS']

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    frames = []
    for rule in ('reset', 'stepwise'):
        d = pd.read_csv(os.path.join(ENG, f'summary_depth_{rule}.csv'))
        d['rule'] = rule
        frames.append(d)
    d = pd.concat(frames, ignore_index=True)
    d['K'] = d.k1 + d.k2
    d['allocation_fraction'] = np.where(d.K > 0, d.k1 / d.K.clip(lower=1), 0.5)
    inv = []
    for row in d[['rule', 'norm', 'k1', 'k2']].itertuples(index=False):
        rec = IR.Record(row.k1, row.k2, 1.0, 1.0, row.rule)
        res = IR.resident(row.norm, rec)
        u = IR.unconditional(row.norm, rec, res=res)
        protected = bool(u['lambda_ALLD'] < -1e-10 and u['lambda_ALLC'] <= 1e-10)
        inv.append(dict(r_resident=u['r_R'], n_stable_resident=res['n_stable'], r_ALLD_mutant=u['r_ALLD'],
                        r_ALLC_mutant=u['r_ALLC'], lambda_ALLD=u['lambda_ALLD'], lambda_ALLC=u['lambda_ALLC'],
                        R_L=u['R_L'], R_U=u['R_U'], disc_locally_protected=protected))
    d = pd.concat([d, pd.DataFrame(inv)], axis=1)
    cols = ['rule', 'norm', 'k1', 'k2', 'K', 'allocation_fraction', 'mean_cooperation', 'cooperative_basin',
            'cooperation_cooperative', 'cooperation_defective', 'outcome_gap_ok', 'n_step_cap', 'r_resident',
            'n_stable_resident', 'r_ALLD_mutant', 'r_ALLC_mutant', 'lambda_ALLD', 'lambda_ALLC', 'R_L', 'R_U',
            'disc_locally_protected', 'max_steps', 'max_final_strategy_residual', 'lattice_max_residual',
            'flagged_cells', 'exact_evaluations']
    d = d[cols].sort_values(['rule', 'norm', 'k1', 'k2']).reset_index(drop=True)
    d.to_csv(os.path.join(OUT, 'depth_results.csv'), index=False)

    best = []
    for rule in ('reset', 'stepwise'):
        for norm in NORMS:
            for K in range(9):
                g = d[(d.rule == rule) & (d.norm == norm) & (d.K == K)].sort_values('mean_cooperation', ascending=False)
                b = g.iloc[0]
                best.append(dict(rule=rule, norm=norm, K=K, k1=int(b.k1), k2=int(b.k2), mean_cooperation=b.mean_cooperation,
                                 cooperative_basin=b.cooperative_basin, allocation_fraction=b.allocation_fraction,
                                 second_k1=int(g.iloc[1].k1) if len(g) > 1 else np.nan,
                                 second_k2=int(g.iloc[1].k2) if len(g) > 1 else np.nan,
                                 gap_to_second=b.mean_cooperation - g.iloc[1].mean_cooperation if len(g) > 1 else np.nan,
                                 worst_k1=int(g.iloc[-1].k1), worst_k2=int(g.iloc[-1].k2),
                                 worst_mean_cooperation=g.iloc[-1].mean_cooperation, n_allocations=len(g)))
    best = pd.DataFrame(best)
    # rank of the other rule's best allocation under each rule
    for i, r in best.iterrows():
        other = best[(best.rule != r.rule) & (best.norm == r.norm) & (best.K == r.K)].iloc[0]
        g = d[(d.rule == r.rule) & (d.norm == r.norm) & (d.K == r.K)].sort_values('mean_cooperation', ascending=False)
        pos = [j for j, row in enumerate(g.itertuples()) if (row.k1, row.k2) == (other.k1, other.k2)][0]
        best.loc[i, 'rank_of_other_rules_best'] = pos + 1
        best.loc[i, 'loss_using_other_rules_best'] = r.mean_cooperation - g.iloc[pos].mean_cooperation
    best.to_csv(os.path.join(OUT, 'best_allocations.csv'), index=False)

    pm, ra = [], []
    for norm in NORMS:
        planes = {}
        for rule in ('reset', 'stepwise'):
            g = d[(d.rule == rule) & (d.norm == norm) & (d.k1 <= 7) & (d.k2 <= 7)]
            b = g.sort_values('mean_cooperation', ascending=False).iloc[0]
            pm.append(dict(rule=rule, norm=norm, k1=int(b.k1), k2=int(b.k2), mean_cooperation=b.mean_cooperation,
                           cooperative_basin=b.cooperative_basin,
                           protected_fraction=float(g.disc_locally_protected.mean())))
            planes[rule] = g.set_index(['k1', 'k2']).mean_cooperation
        a, b = planes['reset'].sort_index(), planes['stepwise'].sort_index()
        rho = spearmanr(a.values, b.values).statistic
        top = lambda s, n: set(s.sort_values(ascending=False).index[:n])
        ra.append(dict(norm=norm, spearman_plane=rho, top5_overlap=len(top(a, 5) & top(b, 5)),
                       top10_overlap=len(top(a, 10) & top(b, 10)),
                       mean_difference=float((b - a).mean()), max_gain=float((b - a).max()),
                       argmax_gain=str((b - a).idxmax()), max_loss=float((b - a).min()), argmax_loss=str((b - a).idxmin())))
    pd.DataFrame(pm).to_csv(os.path.join(OUT, 'plane_maxima.csv'), index=False)
    pd.DataFrame(ra).to_csv(os.path.join(OUT, 'rank_agreement.csv'), index=False)
    print(pd.DataFrame(pm).to_string(index=False))
    print(pd.DataFrame(ra).to_string(index=False))
    print(best[['rule', 'norm', 'K', 'k1', 'k2', 'mean_cooperation', 'gap_to_second', 'rank_of_other_rules_best',
                'loss_using_other_rules_best']].to_string(index=False))

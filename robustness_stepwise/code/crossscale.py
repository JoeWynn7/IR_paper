"""Mean-field versus finite-population reputations at equal strategy frequencies, both rules (Supplementary Fig. S1
analogue extended to the whole depth plane k1, k2 <= 6).

Mean field: stationary reputations r_I relaxed from all-good at f = (1/3, 1/3, 1/3) (Eq. S17 with the rule's map);
Delta r = (r_ALLC + r_DISC)/2 - r_ALLD; with alpha = beta = 1 images are deterministic, and under the conditional-
independence closure two observers disagree about a type-I target with probability 2 r_I (1 - r_I).
Simulation: 30-replicate means of g_I, Delta g and d-bar (../data/recognition/recognition_summary.csv).
Output: ../data/recognition/crossscale.csv and crossscale_summary.csv
"""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import irsim_rules as E

REC = os.path.join(HERE, '..', 'data', 'recognition')

if __name__ == '__main__':
    summ = pd.read_csv(os.path.join(REC, 'recognition_summary.csv'))
    rows = []
    f = np.array([[1 / 3, 1 / 3, 1 / 3]])
    for r in summ.itertuples():
        p = E.params(r.norm, r.k1, r.k2, 1.0, 1.0, rule=r.rule)
        R, res = E.reputations(p, f)
        rc, rd, rr = R[0]
        rows.append(dict(rule=r.rule, norm=r.norm, k1=r.k1, k2=r.k2, r_ALLC_mf=rc, r_ALLD_mf=rd, r_DISC_mf=rr,
                         separation_mf=0.5 * (rc + rr) - rd, disagreement_mf=np.mean([2 * x * (1 - x) for x in (rc, rd, rr)]),
                         g_ALLC_sim=r.g_ALLC, g_ALLD_sim=r.g_ALLD, g_DISC_sim=r.g_DISC, separation_sim=r.separation,
                         disagreement_sim=r.disagreement, residual=res[0]))
    d = pd.DataFrame(rows)
    d['separation_error'] = d.separation_mf - d.separation_sim
    d.to_csv(os.path.join(REC, 'crossscale.csv'), index=False)
    out = []
    for (rule, norm), g in d.groupby(['rule', 'norm']):
        err = np.r_[g.r_ALLC_mf - g.g_ALLC_sim, g.r_ALLD_mf - g.g_ALLD_sim, g.r_DISC_mf - g.g_DISC_sim]
        out.append(dict(rule=rule, norm=norm, rmse_reputation=float(np.sqrt(np.mean(err ** 2))),
                        max_abs_reputation_error=float(np.abs(err).max()),
                        rmse_separation=float(np.sqrt(np.mean(g.separation_error ** 2))),
                        max_abs_separation_error=float(g.separation_error.abs().max()),
                        corr_separation=float(np.corrcoef(g.separation_mf, g.separation_sim)[0, 1])))
    out = pd.DataFrame(out)
    out.to_csv(os.path.join(REC, 'crossscale_summary.csv'), index=False)
    print(out.to_string(index=False))

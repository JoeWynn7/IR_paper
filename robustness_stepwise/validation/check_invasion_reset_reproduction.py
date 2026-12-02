"""Reproduction of verified direct-reset invasion and resident results with the rule-aware module invasion_rules.py.

Compared quantities (rule='reset'):
  1. Supplementary Table S3 / ED4 thresholds: r_R, r_ALLD, r_ALLC, R_L, R_U for none, one-step and selected pairs.
  2. Figure 5a: resident reputation and invasion window delta_c (one-step; (4,3) with alpha = 1); security at alpha = 0.8.
  3. Supplementary Table S4: secure alpha intervals of one-step and selected architectures at b/c = 5.
  4. Depth plane (k1, k2 <= 7): invasion fitnesses of rare ALLD and ALLC (verified engine/analysis.py relaxation).
  5. Extended Data Fig. 9 depth plane (k1, k2 <= 8): number of stable resident roots and the highest stable root.
Writes validation/invasion_reset_reproduction.json.
"""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(HERE, '..', 'code'))
import invasion_rules as IR

V = lambda *p: os.path.join(ROOT, 'verified', *p)
SELECTED = {'SC': (2, 0), 'SH': (3, 0), 'SJ': (4, 3), 'SS': (1, 2)}
rep = {}

# 1. thresholds
thr = pd.read_csv(V('figure3_ed2-ed5_ed9', 'data', 'extended_data_figure4', 'invasion_thresholds.csv'))
worst = {}
for row in thr.itertuples():
    k1, k2, a = {'none': (0, 0, 0.), 'one': (1, 1, 1.), 'multi': (*SELECTED[row.norm], 1.)}[row.condition]
    rec = IR.Record(k1, k2, a, a, 'reset')
    u = IR.unconditional(row.norm, rec)
    for key, mine, ref in [('r_R', u['r_R'], row.g_DISC), ('r_ALLD', u['r_ALLD'], row.g_ALLD), ('r_ALLC', u['r_ALLC'], row.g_ALLC)]:
        worst[key] = max(worst.get(key, 0), abs(mine - ref))
    for key, mine, ref in [('R_L', u['R_L'], row.R_L), ('R_U', u['R_U'], row.R_U)]:
        if np.isfinite(ref) and np.isfinite(mine):
            rel = abs(mine - ref) / abs(ref)
            # R_U = (1 - r_R)/(r_ALLC - r_R) is ill-conditioned when r_ALLC - r_R is tiny: an absolute rounding error
            # of ~1e-15 in the verified reputations gives a relative error of ~1e-15/(r_ALLC - r_R)
            tol = 1e-8 if key == 'R_L' else max(1e-8, 1e-14 / u['gap_ALLC'])
            assert rel < tol, (row.norm, row.condition, key, mine, ref, rel, tol)
            worst[key] = max(worst.get(key, 0), rel)
assert max(worst[k] for k in ('r_R', 'r_ALLD', 'r_ALLC', 'R_L')) < 1e-8, worst
rep['thresholds'] = dict(passed=True, max_abs_or_rel_difference=worst)

# 2. Figure 5a
fig5 = pd.read_csv(V('figure5_ed7', 'data', 'figure5', 'panel_a_summary.csv')).set_index('mechanism')
o1 = IR.odisc('SJ', IR.Record(1, 1, 1, 1, 'reset'))
o2 = IR.odisc('SJ', IR.Record(4, 3, 1, 1, 'reset'))
o3 = IR.odisc('SJ', IR.Record(4, 3, .8, 1, 'reset'))
d = dict(one_step_delta_c=abs(o1['delta_c'] - fig5.loc['one_step', 'delta_c']),
         multistep_delta_c=abs(o2['delta_c'] - fig5.loc['multistep_full', 'delta_c']),
         one_step_rR=abs(o1['r_R'] - fig5.loc['one_step', 'r_R']),
         multistep_rR=abs(o2['r_R'] - fig5.loc['multistep_full', 'r_R']),
         adjusted_rR=abs(o3['r_R'] - fig5.loc['multistep_adjusted', 'r_R']),
         adjusted_lambda_prime_0=abs(o3['lambda_prime_0'] - fig5.loc['multistep_adjusted', 'lambda_prime_0']))
assert max(d.values()) < 1e-9 and o3['secure'] and not o2['secure'] and abs(o3['H_min'] - 0.20366) < 5e-6, (d, o3['H_min'])
rep['figure5a'] = dict(passed=True, differences=d, H_min_alpha08=o3['H_min'])

# 3. secure intervals
sec = pd.read_csv(V('figure5_ed7', 'data', 'extended_data_figure7', 'c_secure_alpha_intervals.csv'))
rows = []
for row in sec.itertuples():
    ints, _ = IR.secure_intervals(row.norm, row.k1, row.k2, 1.0, 'reset', 5.0)
    assert len(ints) == 1, (row.norm, row.k1, row.k2, ints)
    I = ints[0]
    rows.append(dict(norm=row.norm, k1=row.k1, k2=row.k2, alpha_lower=I['alpha_lower'], ref_lower=row.alpha_lower,
                     alpha_upper=I['alpha_upper'], ref_upper=row.alpha_upper, lower_type=I['lower_type'],
                     ref_lower_reason=row.lower_reason, upper_type=I['upper_type'], ref_upper_reason=row.upper_reason))
    assert abs(I['alpha_lower'] - row.alpha_lower) < 1e-8 and abs(I['alpha_upper'] - row.alpha_upper) < 1e-8, rows[-1]
    assert I['lower_included'] == bool(row.lower_included) and I['upper_included'] == bool(row.upper_included)
rep['secure_intervals'] = dict(passed=True, rows=rows)

# 4. depth plane invasion fitnesses
dp = pd.read_csv(V('figure4_ed6', 'data', 'extended_data_figure6', 'depth_plane_results.csv'))
wl = [0.0, 0.0]
mism = []
for row in dp.itertuples():
    u = IR.unconditional(row.norm, IR.Record(row.k1, row.k2, 1, 1, 'reset'))
    e = (abs(u['lambda_ALLD'] - row.lambda_ALLD), abs(u['lambda_ALLC'] - row.lambda_ALLC))
    wl = [max(wl[0], e[0]), max(wl[1], e[1])]
    if max(e) > 1e-7:
        mism.append((row.norm, row.k1, row.k2, e))
assert not mism, mism
rep['depth_plane_invasion'] = dict(passed=True, max_abs_difference_lambda_ALLD=wl[0], max_abs_difference_lambda_ALLC=wl[1])

# 5. ED9 root counts and highest root
ed9 = pd.read_csv(V('figure3_ed2-ed5_ed9', 'data', 'extended_data_figure2', 'k1_k2_summary.csv'))
bad = []
wr = 0.0
for row in ed9.itertuples():
    if row.near_fold:
        continue
    res = IR.resident(row.norm, IR.Record(row.k1, row.k2, 1, 1, 'reset'))
    if res['n_stable'] != row.n_stable:
        bad.append((row.norm, row.k1, row.k2, res['n_stable'], row.n_stable))
    wr = max(wr, abs(res['r_R'] - row.high))
assert not bad and wr < 1e-9, (bad, wr)
rep['ed9_roots'] = dict(passed=True, max_abs_difference_high_root=wr, conditions=int((~ed9.near_fold).sum()))

with open(os.path.join(HERE, 'invasion_reset_reproduction.json'), 'w') as fh:
    json.dump(rep, fh, indent=1, default=float)
print('all reproduction checks passed:', ', '.join(rep))

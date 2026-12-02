"""The rule-aware engine (irsim_rules, rule='reset') reproduces the verified depth scan.

Compares ../data/engine/summary_depth_reset.csv (264 conditions, written by code/scan_rules.py depth_reset) with
the verified scan summaries ../../verified/engine/results/summary_depth_w*.csv, which were computed in float64
before the figure tables were rebuilt from float32 final states. Also checks that conditions with k1, k2 <= 1
give identical results under both rules (identical Markov chains).
Writes validation/engine_reset_reproduction.json.
"""
import json, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
new = pd.read_csv(os.path.join(HERE, '..', 'data', 'engine', 'summary_depth_reset.csv'))
ref = pd.concat([pd.read_csv(os.path.join(HERE, '..', '..', 'verified', 'engine', 'results', f'summary_depth_w{w}.csv'))
                 for w in (0, 1)])
key = ['norm', 'k1', 'k2']
m = new.merge(ref, on=key, suffixes=('', '_ver'))
assert len(m) == 264 == len(new) == len(ref)
exact_mean = bool((m.mean_cooperation == m.mean_cooperation_ver).all())
same_counts = bool((m.exact_evaluations == m.exact_evaluations_ver).all() and (m.flagged_cells == m.flagged_cells_ver).all()
                   and (m.max_steps == m.max_steps_ver).all() and (m.n_step_cap == m.n_step_cap_ver).all())
max_diff = float((m.mean_cooperation - m.mean_cooperation_ver).abs().max())
assert exact_mean and same_counts, (max_diff,)
report = dict(conditions=len(m), mean_cooperation_bitwise_identical=exact_mean, max_abs_difference=max_diff,
              lattice_and_step_counts_identical=same_counts)

step_csv = os.path.join(HERE, '..', 'data', 'engine', 'summary_depth_stepwise.csv')
if os.path.exists(step_csv):
    st = pd.read_csv(step_csv)
    s = st.merge(new, on=key, suffixes=('_step', '_reset'))
    low = s[(s.k1 <= 1) & (s.k2 <= 1)]
    # identical chains; the two C functions evaluate the same rational map by different formulas, so the results agree
    # to rounding level (not necessarily bitwise)
    dmax = float((low.mean_cooperation_step - low.mean_cooperation_reset).abs().max())
    ident = bool(dmax < 1e-12 and (low.cooperative_basin_step == low.cooperative_basin_reset).all())
    assert ident and len(low) == 16
    report.update(stepwise_equals_reset_for_depths_le_1=ident, n_identical_conditions=len(low),
                  max_abs_difference_depths_le_1=dmax)
with open(os.path.join(HERE, 'engine_reset_reproduction.json'), 'w') as fh:
    json.dump(report, fh, indent=1)
print(report)

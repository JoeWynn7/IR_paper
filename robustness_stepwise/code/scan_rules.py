"""Resumable parameter scans with the rule-aware engine (irsim_rules), parallel over conditions.

Usage:  python scan_rules.py <scan> [n_processes]

Scans
  depth_reset     264 conditions of ../../verified/engine/scan.py 'depth' (K<=8 and k1,k2<=7), direct reset.
                  Reproduction of the verified Figure 4 / depth-plane data (validation of the engine copy).
  depth_stepwise  the same 264 conditions under stepwise updating.
  initial         all-good versus all-bad initial reputations (protocol of ../../verified/engine/initial_reputation.py)
                  for the architectures listed in INITIAL_ARCHS, both rules.
  depth_bc        the K <= 8 allocations at b/c = 3 and 8, both rules (stepwise rows for k1, k2 <= 1 omitted:
                  identical chains).
  ratio           benefit-to-cost scan (8 scrambled-Sobol samples of 512 starts, ratios of the verified ED4 scan)
                  for the architectures listed in RATIO_ARCHS, both rules.
Every condition writes one summary row to ../data/engine/summary_<scan>.csv and its per-trajectory final states to
../data/engine/states_<scan>/<job>.npy (final f_ALLC, f_ALLD, f_DISC, r_ALLC, r_ALLD, r_DISC, intended cooperation,
window-averaged intended cooperation). Outcome classes and summary statistics use ../../verified/engine/analysis.py.
"""
import os, sys, time, json
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'verified', 'engine'))
import irsim_rules as E
import analysis as VA          # verified outcome definitions (unchanged)

OUT = os.path.join(HERE, '..', 'data', 'engine')
E1 = E2 = 0.02
DEPTH_PAIRS = sorted({(a, b) for a in range(9) for b in range(9) if a + b <= 8} | {(a, b) for a in range(8) for b in range(8)})
RATIOS = np.unique(np.r_[1.001, np.linspace(1.1, 7, 31), np.linspace(7.25, 10, 12), 5.])   # = verified ED4 ratios
AVG_TIME, DT = 2.0e4, 0.2

# Architectures for the robustness analyses; the stepwise-selected pairs are added after the recognition analysis
# (see ../data/recognition/selected_architectures.csv) through the environment variable STEPWISE_ARCHS (json dict).
_extra = json.loads(os.environ.get('STEPWISE_ARCHS', '{}'))
def arch_set(norm):
    s = {('none', 0, 0, 0., 0.), ('one', 1, 1, 1., 1.), ('reset_selected', *E.SELECTED_DEPTHS[norm], 1., 1.)}
    for label, pair in _extra.get(norm, {}).items():
        s.add((label, int(pair[0]), int(pair[1]), 1., 1.))
    return sorted(s)


def jobs(scan):
    J = []
    if scan in ('depth_reset', 'depth_stepwise'):
        rule = scan.split('_')[1]
        for norm in E.NORMS:
            for k1, k2 in DEPTH_PAIRS:
                J.append(dict(norm=norm, rule=rule, k1=k1, k2=k2, alpha=1.0, beta=1.0, r_init=1.0, sample='halton2026',
                              ratio=5.0, avg_steps=0))
    elif scan == 'depth_bc':     # Fig. 4 allocations (K <= 8) at two further benefit-to-cost ratios
        for rule in ('reset', 'stepwise'):
            for norm in E.NORMS:
                for k1, k2 in DEPTH_PAIRS:
                    if k1 + k2 > 8 or (rule == 'stepwise' and k1 <= 1 and k2 <= 1):
                        continue
                    for ratio in (3.0, 8.0):
                        J.append(dict(norm=norm, rule=rule, k1=k1, k2=k2, alpha=1.0, beta=1.0, r_init=1.0,
                                      sample='halton2026', ratio=ratio, avg_steps=0))
    elif scan == 'initial':
        for rule in ('reset', 'stepwise'):
            for norm in E.NORMS:
                for label, k1, k2, a, b in arch_set(norm):
                    if rule == 'stepwise' and k1 <= 1 and k2 <= 1:
                        continue          # identical chains under both rules
                    for r0 in (1.0, 0.0):
                        J.append(dict(norm=norm, rule=rule, arch=label, k1=k1, k2=k2, alpha=a, beta=b, r_init=r0,
                                      sample='halton2026', ratio=5.0, avg_steps=int(round(AVG_TIME / DT))))
    elif scan == 'ratio':
        for rule in ('reset', 'stepwise'):
            for norm in E.NORMS:
                for label, k1, k2, a, b in arch_set(norm):
                    if rule == 'stepwise' and k1 <= 1 and k2 <= 1:
                        continue          # identical chains under both rules
                    for ratio in RATIOS:
                        J.append(dict(norm=norm, rule=rule, arch=label, k1=k1, k2=k2, alpha=a, beta=b, r_init=1.0,
                                      sample='sobol2026-2033', ratio=float(ratio), avg_steps=0))
    else:
        raise ValueError(scan)
    for j, spec in enumerate(J):
        spec['job'] = j
    return J


def starts(sample):
    if sample == 'halton2026':
        return E.halton_shifted(512, 2026)
    return np.vstack([E.sobol_scrambled(512, s) for s in range(2026, 2034)])


def run_job(scan, spec):
    t0 = time.time()
    p = E.params(spec['norm'], spec['k1'], spec['k2'], spec['alpha'], spec['beta'], E1, E2, 5.0, 1.0, rule=spec['rule'])
    F0 = starts(spec['sample'])
    out, info = E.run(p, F0, bs=np.array([spec['ratio']]), r_init=spec['r_init'], avg_steps=spec['avg_steps'])
    o = out[0]
    rho = (1 - E1) * (o[:, 9] if spec['avg_steps'] else o[:, 6])
    row = dict(spec)
    row.update(b_over_c=spec['ratio'], e1=E1, e2=E2, n_initial=len(F0))
    row.update(VA.summarize_outcomes(rho))
    if spec['sample'] != 'halton2026':
        per = rho.reshape(8, 512).mean(1)
        row.update(sem_mean_cooperation=float(per.std(ddof=1) / np.sqrt(8)),
                   **{f'mean_cooperation_sample{q}': float(per[q]) for q in range(8)})
    spread = (1 - E1) * (o[:, 11] - o[:, 10])
    row.update(n_oscillating=int((spread > 0.01).sum()), max_steps=int(o[:, 7].max()),
               n_step_cap=int((o[:, 7] >= 400 * 500).sum()), max_final_strategy_residual=float(o[:, 8].max()),
               lattice_max_residual=info[0], flagged_cells=int(info[1]), exact_evaluations=int(info[2]),
               seconds=time.time() - t0)
    states = np.column_stack([o[:, :7], o[:, 9]]).astype(np.float64)
    return row, states


if __name__ == '__main__':
    scan = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else os.cpu_count()
    os.makedirs(os.path.join(OUT, f'states_{scan}'), exist_ok=True)
    out_csv = os.path.join(OUT, f'summary_{scan}.csv')
    done = set(pd.read_csv(out_csv)['job']) if os.path.exists(out_csv) else set()
    J = [s for s in jobs(scan) if s['job'] not in done]
    # longest jobs first (deep architectures, stepwise) to balance the pool
    J.sort(key=lambda s: -(s['k1'] + s['k2']))
    print(scan, len(J), 'jobs to run', flush=True)
    with ProcessPoolExecutor(nproc) as pool:
        futures = {pool.submit(run_job, scan, s): s for s in J}
        for fut in as_completed(futures):
            row, states = fut.result()
            np.save(os.path.join(OUT, f'states_{scan}', f"{row['job']}.npy"), states)
            pd.DataFrame([row]).to_csv(out_csv, mode='a', header=not os.path.exists(out_csv), index=False)
            print(scan, row['job'], row['norm'], row['rule'], row['k1'], row['k2'], 'r0=%g' % row['r_init'],
                  'b/c=%g' % row['b_over_c'], 'coop %.4f' % row['mean_cooperation'], '%.1fs' % row['seconds'], flush=True)
    print('DONE', scan)

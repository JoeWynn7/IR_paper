"""Recognition analysis (Fig. 2e-h / Extended Data Fig. 1 protocol) under stepwise updating.

Protocol identical to ../../verified/figure2_ed1/Extended_Data_Figure1.ipynb: N = 150 (50 per strategy), k1, k2 in
0..6, alpha = beta = 1, e1 = e2 = 0.02, 30 replicates per condition, 1,000 sweeps (sweep = n_DISC * N events),
statistics averaged over sweeps 800-1,000 every 5 sweeps, drift criterion on the two half-window differences, and
extension of failing conditions to 3,000, 10,000 and 50,000 sweeps (burn-in 80%). Seeds are those of the verified
direct-reset runs (common random numbers).

Usage: python recognition_rules.py [n_threads]
Writes ../data/recognition/recognition_raw_stepwise.csv (replicate rows), recognition_summary_stepwise.csv,
selected_architectures.csv, threshold_sensitivity.csv (both rules; the direct-reset rows are recomputed from the
verified replicate table with the same functions), extensions_stepwise.csv.
"""
import os, sys, time, json, threading
import numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ibsim

OUT = os.path.join(HERE, '..', 'data', 'recognition')
VERIFIED_RAW = os.path.join(HERE, '..', '..', 'verified', 'figure2_ed1', 'data', 'extended_data_figure1', 'recognition_raw.csv')
PAIRS = [(k1, k2) for k1 in range(7) for k2 in range(7)]
G_VALUES = [0.70, 0.75, 0.80, 0.85, 0.90]
D_VALUES = [0.05, 0.075, 0.10, 0.125, 0.15]


CHECKPOINT = os.path.join(OUT, 'recognition_checkpoint_stepwise.csv')
_lock = threading.Lock()


def load_checkpoint():
    """Replicate rows already simulated (any duration), keyed by (norm, k1, k2, replicate, sweeps)."""
    if not os.path.exists(CHECKPOINT):
        return {}
    d = pd.read_csv(CHECKPOINT).dropna(subset=['separation', 'disagreement', 'sweep_count'])
    return {(r['norm'], int(r['k1']), int(r['k2']), int(r['replicate']), int(r['sweep_count'])): r
            for r in d.to_dict('records')}


def run_tasks(tasks, sweeps, nthreads):
    """Simulate (norm, k1, k2, replicate) tasks at the given duration; every finished replicate is appended to the
    checkpoint file at once, and replicates already in the checkpoint are not simulated again."""
    done = load_checkpoint()
    todo = [t for t in tasks if (*t, sweeps) not in done]
    print(f'{len(tasks) - len(todo)} of {len(tasks)} runs ({sweeps} sweeps) restored from the checkpoint', flush=True)
    def one(t):
        norm, k1, k2, rep = t
        row, _, _ = ibsim.simulate(norm, k1, k2, rep, 'stepwise', sweeps=sweeps)
        with _lock:
            pd.DataFrame([row]).to_csv(CHECKPOINT, mode='a', header=not os.path.exists(CHECKPOINT), index=False)
        return row
    t0 = time.time()
    with ThreadPoolExecutor(nthreads) as pool:
        for i, row in enumerate(pool.map(one, todo)):
            if (i + 1) % 300 == 0:
                print(f'{i + 1}/{len(todo)} runs ({sweeps} sweeps), {time.time() - t0:.0f}s', flush=True)
    done = load_checkpoint()
    return [done[(*t, sweeps)] for t in tasks]


def selection_tables(summary, rule):
    sel, sens = [], []
    for norm in ibsim.NORMS:
        peers = summary[(summary.rule == rule) & (summary.norm == norm)].to_dict('records')
        for conservative in (False, True):
            for g in G_VALUES:
                for d in D_VALUES:
                    c = ibsim.choose(peers, g, d, conservative)
                    sens.append(dict(rule=rule, norm=norm, separation_threshold=g, disagreement_threshold=d,
                                     selection='pointwise_CI' if conservative else 'mean', found=c is not None,
                                     k1=c['k1'] if c else np.nan, k2=c['k2'] if c else np.nan, K=c['K'] if c else np.nan))
        c = ibsim.choose(peers)
        cc = ibsim.choose(peers, conservative=True)
        sel.append(dict(rule=rule, norm=norm, k1=c['k1'] if c else np.nan, k2=c['k2'] if c else np.nan,
                        K=c['K'] if c else np.nan, separation=c['separation'] if c else np.nan,
                        separation_lo=c['separation_lo'] if c else np.nan, separation_hi=c['separation_hi'] if c else np.nan,
                        disagreement=c['disagreement'] if c else np.nan, disagreement_lo=c['disagreement_lo'] if c else np.nan,
                        disagreement_hi=c['disagreement_hi'] if c else np.nan,
                        ci_selected=f"({cc['k1']},{cc['k2']})" if cc else 'none'))
    return pd.DataFrame(sel), pd.DataFrame(sens)


if __name__ == '__main__':
    nthreads = int(sys.argv[1]) if len(sys.argv) > 1 else os.cpu_count()
    os.makedirs(OUT, exist_ok=True)
    raw_csv = os.path.join(OUT, 'recognition_raw_stepwise.csv')
    tasks = [(norm, k1, k2, rep) for norm in ibsim.NORMS for k1, k2 in PAIRS for rep in range(ibsim.CFG['repetitions'])]
    raw = run_tasks(tasks, 1000, nthreads)
    extensions = []
    for duration in (3000, 10000, 50000):
        summary = ibsim.summarize(raw)
        failed = sorted((r.norm, int(r.k1), int(r.k2)) for r in summary.itertuples() if not r.convergence_flag)
        if not failed:
            break
        print('extending to', duration, 'sweeps:', failed, flush=True)
        tasks = [(*key, rep) for key in failed for rep in range(ibsim.CFG['repetitions'])]
        extra = run_tasks(tasks, duration, nthreads)
        raw = [r for r in raw if (r['norm'], int(r['k1']), int(r['k2'])) not in set(failed)] + extra
        extensions += [dict(norm=n, k1=a, k2=b, sweeps=duration, burnin=int(0.8 * duration)) for n, a, b in failed]
    raw = sorted(raw, key=lambda r: (r['norm'], int(r['k1']), int(r['k2']), int(r['replicate'])))
    pd.DataFrame(raw).to_csv(raw_csv, index=False)
    pd.DataFrame(extensions, columns=['norm', 'k1', 'k2', 'sweeps', 'burnin']).to_csv(
        os.path.join(OUT, 'extensions_stepwise.csv'), index=False)
    # summaries of both rules with identical functions (reset from the verified replicate table)
    ver = pd.read_csv(VERIFIED_RAW)
    ver['rule'] = 'reset'
    keep = ['rule', 'norm', 'k1', 'k2', 'replicate', 'seed', 'n_samples', *ibsim.METRICS, 'separation', 'disagreement',
            'separation_half_drift', 'disagreement_half_drift', 'sweep_count', 'burnin', 'interval']
    both = pd.concat([ver[keep], pd.DataFrame(raw)[keep]], ignore_index=True)
    summary = ibsim.summarize(both.to_dict('records'))
    summary.to_csv(os.path.join(OUT, 'recognition_summary.csv'), index=False)
    sels, senss = zip(*(selection_tables(summary, rule) for rule in ('reset', 'stepwise')))
    pd.concat(sels).to_csv(os.path.join(OUT, 'selected_architectures.csv'), index=False)
    pd.concat(senss).to_csv(os.path.join(OUT, 'threshold_sensitivity.csv'), index=False)
    print(pd.concat(sels)[['rule', 'norm', 'k1', 'k2', 'separation', 'disagreement', 'ci_selected']].to_string(index=False))
    unresolved = summary[~summary.convergence_flag]
    print('conditions failing the drift criterion after extension:', unresolved[['rule', 'norm', 'k1', 'k2']].values.tolist())

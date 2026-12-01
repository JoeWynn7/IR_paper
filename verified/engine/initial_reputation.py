"""Population-level initial-reputation robustness (revised Extended Data Figure 2, panel e).
For each norm and inertia condition, the 512 shifted-Halton initial compositions of Figure 4 are integrated with the
main-model engine. At every evaluation of the replicator field (every composition along every trajectory) the
reputations are relaxed afresh from the same fixed initial state, either all-good (r = 1, identical to the main
model) or all-bad (r = 0); nothing is carried over from the previous step.
Long-run cooperation is the intended cooperation averaged over a window of AVG_TIME time units that follows the
stopping rule of the main model (or the integration cap). For converged trajectories this equals the final value;
it also gives a well-defined value for trajectories that keep oscillating (SC one-step from all-bad, which cycle
across the fold of the all-bad reputation branch).
Writes results/summary_initial_reputation.csv and results/states_initial_reputation/<norm>_<condition>_<r0>.npy
(final f_ALLC, f_ALLD, f_DISC, r_ALLC, r_ALLD, r_DISC, final intended cooperation, window-averaged intended
cooperation, window minimum, window maximum). Resumable.
Usage: python initial_reputation.py [n_processes]   (default: all cores; the 512 starts of each condition are split
across processes, which does not change any trajectory)."""
import os, sys, time, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import irsim

E1 = E2 = 0.02
DT = 0.2                 # integration step of the main model
AVG_TIME = 2.0e4         # averaging window (time units) after the stopping rule
CYCLE_TOL = 0.01         # a trajectory counts as oscillating if realized cooperation varies by more than this
CONDITIONS = {'none': lambda n: (0, 0, 0., 0.), 'one': lambda n: (1, 1, 1., 1.),
              'multi': lambda n: (*irsim.SELECTED_DEPTHS[n], 1., 1.)}

def _run_part(args):
    p, F, r0 = args
    out, info = irsim.run(p, F, bs=(5.0,), r_init=r0, dt=DT, avg_steps=int(round(AVG_TIME / DT)))
    return out[0], info

def run_split(pool, p, F0, r0, parts):
    """irsim.run on consecutive blocks of F0 in parallel; rows are returned in the order of F0."""
    res = list(pool.map(_run_part, [(p, F, r0) for F in np.array_split(F0, parts)]))
    o = np.vstack([r[0] for r in res]); infos = np.array([r[1] for r in res])
    assert np.all(infos[:, 1] == infos[0, 1])   # identical lattice in every block
    return o, (infos[:, 0].max(), infos[0, 1], infos[:, 2].sum(), infos[0, 3])

if __name__ == '__main__':
    out_csv = 'results/summary_initial_reputation.csv'
    os.makedirs('results/states_initial_reputation', exist_ok=True)
    done = set()
    if os.path.exists(out_csv):
        d = pd.read_csv(out_csv); done = set(zip(d.norm, d.condition, d.initial_reputation))
    F0 = irsim.halton_shifted(512, 2026)
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else os.cpu_count()
    pool = ProcessPoolExecutor(nproc)
    for norm in irsim.NORMS:
        for cond, arch in CONDITIONS.items():
            for r0, label in ((1.0, 'all_good'), (0.0, 'all_bad')):
                if (norm, cond, label) in done: continue
                t0 = time.time()
                p = irsim.params(norm, *arch(norm), E1, E2, 5.0, 1.0)
                o, info = run_split(pool, p, F0, r0, 8 * nproc)
                rho = (1 - E1) * o[:, 9]                      # window-averaged realized cooperation
                spread = (1 - E1) * (o[:, 11] - o[:, 10])
                np.save(f'results/states_initial_reputation/{norm}_{cond}_{label}.npy',
                        np.column_stack([o[:, :7], o[:, 9:12]]).astype(np.float64))
                row = dict(norm=norm, condition=cond, k1=arch(norm)[0], k2=arch(norm)[1], initial_reputation=label,
                           n_initial=len(F0), averaging_time=AVG_TIME, mean_cooperation=rho.mean(),
                           mean_cooperation_endpoint=(1 - E1) * o[:, 6].mean(),
                           n_oscillating=int((spread > CYCLE_TOL).sum()), max_cooperation_range=float(spread.max()),
                           sem_cooperation=rho.std(ddof=1) / np.sqrt(len(rho)),
                           n_defective=int((rho < 0.05).sum()), n_cooperative=int((rho >= 0.05).sum()),
                           max_steps=int(o[:, 7].max()), n_step_cap=int((o[:, 7] >= 400 * 500).sum()),
                           max_final_strategy_residual=float(o[:, 8].max()), lattice_max_residual=info[0],
                           flagged_cells=int(info[1]), exact_evaluations=int(info[2]), seconds=time.time() - t0)
                pd.DataFrame([row]).to_csv(out_csv, mode='a', header=not os.path.exists(out_csv), index=False)
                print(norm, cond, label, 'coop %.4f' % row['mean_cooperation'], '%.0fs' % row['seconds'], flush=True)
    pool.shutdown()
    print('DONE initial reputation')

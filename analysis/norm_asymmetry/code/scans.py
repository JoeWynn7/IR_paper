"""Resumable parameter scans over continuous norms (p, q) and depth allocations (k1, k2).

For every condition the scan records, with exactly the manuscript's definitions:
  * reputational discrimination at equal strategy frequencies (mean-field Delta r, Eq. S-theory-separation)
    and mean-field disagreement d = sum_I f_I 2 r_I (1 - r_I);
  * the homogeneous-DISC resident reached from all-good reputations, the number of stable resident
    roots (bistability), and local protection of pure DISC against rare ALLC and ALLD (R_L < b/c < R_U);
  * the threshold DISC frequency on the ALLD-DISC edge above which DISC out-earns ALLD on the
    all-good-selected branch (edge threshold f*);
  * mean long-run realized cooperation over the 512 shifted-Halton initial compositions, the cooperative
    basin and the conditional cooperation (verified engine, identical settings to Fig. 4).

Usage:  python scans.py interp [nproc]     # q = 1, p = 0..1 (21 values), all (k1,k2) with K <= 8
        python scans.py pq [nproc]         # p, q = 0, 0.2, ..., 1 (6 x 6), K in {0, 3, 5}
        python scans.py interp_q0 [nproc]  # q = 0, p = 0, 0.1, ..., 1 (SH -> SC), K <= 8   (control)
"""
import os, sys, time, json
import numpy as np, pandas as pd
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nalib as L
sys.path.insert(0, L.ENGINE)
import analysis as EA

DATA = os.path.join(HERE, '..', 'data')
F0 = L.starts512()
EDGE_F = np.concatenate([np.linspace(0.002, 0.1, 50), np.linspace(0.1, 1.0, 451)[1:]])


def edge_threshold(p, q, k1, k2):
    """ALLD-DISC edge: normalized advantage A(f) = (b/c) f (r_DISC - r_ALLD) - rbar on the all-good branch."""
    F = np.column_stack([np.zeros_like(EDGE_F), 1 - EDGE_F, EDGE_F])
    R, _ = L.stationary(p, q, k1, k2, F)
    rbar = (F * R).sum(1)
    adv = L.BC * EDGE_F * (R[:, 2] - R[:, 1]) - rbar
    neg = np.where(adv <= 0)[0]
    if len(neg) == 0:
        return 0.0, False, adv
    i = neg[-1]
    if i == len(EDGE_F) - 1:
        return 1.0, False, adv
    # linear interpolation of the crossing; flag a discontinuity of the selected branch
    f_star = EDGE_F[i] - adv[i] * (EDGE_F[i + 1] - EDGE_F[i]) / (adv[i + 1] - adv[i])
    jump = abs(R[i + 1, 2] - R[i, 2]) > 0.05
    return float(f_star), bool(jump), adv


def job(spec):
    p, q, k1, k2 = spec['p'], spec['q'], spec['k1'], spec['k2']
    a = b = 1.0
    t0 = time.time()
    row = dict(spec)
    # recognition statistics at equal frequencies
    R, res = L.stationary(p, q, k1, k2, L.EQUAL[None, :])
    r = R[0]
    row.update(r_ALLC=r[0], r_ALLD=r[1], r_DISC=r[2], Dr=float(L.separation(r)),
               dbar=float(np.sum(L.EQUAL * 2 * r * (1 - r))), res_equal=float(res[0]))
    A = L.assessment(p, q)
    u = L.inputs(r, L.EQUAL, A)
    row.update(u_ALLC=u[0], u_ALLD=u[1], u_DISC=u[2])
    # homogeneous resident
    roots = L.resident_roots(p, q, k1, k2)
    stable = [x for x, d in roots if d < 0]
    row.update(n_roots=len(roots), n_stable=len(stable), bistable=len(stable) > 1,
               r_low=min(stable) if stable else np.nan, r_high=max(stable) if stable else np.nan)
    inv = L.resident_invasion(p, q, k1, k2)
    row.update(rR=inv['rR'], rR_ALLC=inv['rC'], rR_ALLD=inv['rD'], lamD=inv['lamD'], lamC=inv['lamC'],
               RL=inv['RL'], RU=inv['RU'], protected=bool(inv['protected']))
    # ALLD-DISC edge
    fstar, jump, _ = edge_threshold(p, q, k1, k2)
    row.update(edge_fstar=fstar, edge_jump=jump)
    # evolution
    o, info = L.run_evolution(p, q, k1, k2, F0)
    rho = (1 - L.E1) * o[:, 6]
    s = EA.summarize_outcomes(rho)
    row.update(mean_cooperation=s['mean_cooperation'], cooperative_basin=s['cooperative_basin'],
               cooperation_cooperative=s['cooperation_cooperative'], outcome_gap_ok=s['outcome_gap_ok'],
               max_steps=int(o[:, 7].max()), n_step_cap=int((o[:, 7] >= 400 * 500).sum()),
               f_ALLC_mean=float(o[:, 0].mean()), f_ALLD_mean=float(o[:, 1].mean()), f_DISC_mean=float(o[:, 2].mean()),
               seconds=time.time() - t0)
    return row, rho.astype(np.float32)


def jobs(name):
    J = []
    if name in ('interp', 'interp_q0'):
        q = 1.0 if name == 'interp' else 0.0
        for p in np.round(np.linspace(0, 1, 21 if name == 'interp' else 11), 4):
            for K in range(0, 9):
                for k1 in range(K + 1):
                    J.append(dict(p=float(p), q=q, k1=k1, k2=K - k1, K=K))
    elif name == 'pq':
        for p in np.round(np.linspace(0, 1, 6), 4):
            for q in np.round(np.linspace(0, 1, 6), 4):
                for K in (0, 3, 5):
                    for k1 in range(K + 1):
                        J.append(dict(p=float(p), q=float(q), k1=k1, k2=K - k1, K=K))
    return J


if __name__ == '__main__':
    name = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    out_csv = os.path.join(DATA, f'scan_{name}.csv')
    out_npz = os.path.join(DATA, f'scan_{name}_final_rho.npz')
    os.makedirs(DATA, exist_ok=True)
    J = jobs(name)
    key = lambda s: (round(s['p'], 4), round(s['q'], 4), s['k1'], s['k2'])
    done = set()
    if os.path.exists(out_csv):
        d = pd.read_csv(out_csv)
        done = {key(r) for r in d.to_dict('records')}
    todo = [s for s in J if key(s) not in done]
    print(f'{name}: {len(J)} conditions, {len(todo)} to do', flush=True)
    rhos = dict(np.load(out_npz)) if os.path.exists(out_npz) else {}
    with Pool(nproc) as pool:
        for i, (row, rho) in enumerate(pool.imap_unordered(job, todo)):
            pd.DataFrame([row]).to_csv(out_csv, mode='a', header=not os.path.exists(out_csv), index=False)
            rhos['p%.4f_q%.4f_k1%d_k2%d' % (row['p'], row['q'], row['k1'], row['k2'])] = rho
            if i % 25 == 0:
                np.savez_compressed(out_npz, **rhos)
                print(i, row['p'], row['q'], row['k1'], row['k2'], 'rho=%.4f Dr=%.3f %.1fs' % (
                    row['mean_cooperation'], row['Dr'], row['seconds']), flush=True)
    np.savez_compressed(out_npz, **rhos)
    print('DONE', name, flush=True)

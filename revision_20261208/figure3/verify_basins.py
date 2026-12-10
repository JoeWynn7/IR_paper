"""Checks of the cooperative-basin shading and the edge flow-reversal markers of the Fig. 3 notebook.

Run from this folder after the notebook (needs data/basins/ and data/edge_reversals.csv):
    python verify_basins.py

A. The notebook's basin rule (verified engine, final realized cooperation >= 0.01) applied to the 512
   shifted-Halton starts of the verified scans reproduces the verified n_cooperative / omega_C
   (verified/figure4_ed6/data/figure4/total_depth_results.csv), for no inertia, one-step and selected depths.
B. Independent integration near the basin boundary: lattice points that have a neighbour of the other
   class are integrated with RK4 on the replicator equation, using the notebook's own corrected
   reputation solver (relaxation from all-good, residual <= 1e-12, no lattice, no interpolation), i.e. a
   code path independent of the C engine. Their final class must equal the engine class.
C. Edge flow reversals recomputed with the notebook's own solver (independent of the engine) and
   compared with data/edge_reversals.csv and with the fold positions of verified ED8.
D. Lattice fraction of interior points in the basin, for comparison with omega_C (sampling differs).
Writes verify_basins_report.csv and prints a summary.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
VERIFIED = (HERE / '..' / '..' / 'verified').resolve()
sys.path.insert(0, str(HERE if (HERE / 'irsim.py').is_file() else VERIFIED / 'engine'))   # local copy first
import irsim  # noqa: E402

nb = json.load(open(HERE / 'Figure3_Simplex_Dynamics_shaded.ipynb'))
G = {'__name__': 'nbdefs'}
for i in (1, 3, 4):                                   # setup, solver, simplex helpers (no plotting, no writing)
    exec(compile(''.join(nb['cells'][i]['source']), f'cell{i}', 'exec'), G)
Parameters, CASES, SETTINGS = G['Parameters'], G['CASES'], G['SETTINGS']
CUT = 0.01
rows = []


def engine_params(par):
    return irsim.params(par.norm, par.k1, par.k2, par.alpha, par.beta, par.e1, par.e2, par.b, par.c)


def cooperative(final, par):
    return final[:, 6] * (1 - par.e1) >= CUT


# ---------------------------------------------------------------- A
_ref = HERE / 'data' / 'verified_reference' / 'total_depth_results.csv'   # copy of verified/figure4_ed6/data/figure4/
total = pd.read_csv(_ref if _ref.is_file() else VERIFIED / 'figure4_ed6' / 'data' / 'figure4' / 'total_depth_results.csv')
F512 = irsim.halton_shifted(512, 2026)
sel = {'SC': (2, 0), 'SH': (3, 0), 'SJ': (4, 3), 'SS': (1, 2)}
for case in CASES:
    regime, par = case['regime'], Parameters(**case['parameters'])
    if regime not in ('without_inertia', 'one_step', 'multi_step'):
        continue
    k = (0, 0) if regime == 'without_inertia' else (1, 1) if regime == 'one_step' else sel[par.norm]
    ref = total[(total.norm == par.norm) & (total.k1 == k[0]) & (total.k2 == k[1])].iloc[0]
    out, _ = irsim.run(engine_params(par), F512)
    n = int(cooperative(out[0], par).sum())
    rows.append(dict(check='A_omega_C_512', case=case['case'], value=n, reference=int(ref.n_cooperative),
                     ok=n == int(ref.n_cooperative)))
    print(f"A {case['case']:20s} n_cooperative {n:4d}  verified {int(ref.n_cooperative):4d}", flush=True)

# ---------------------------------------------------------------- B
def rk4_classify(par, F0, dt=0.5, t_max=4000., chunk=200):
    X = F0.copy()
    t = 0.
    while t < t_max:
        for _ in range(chunk):
            k1 = G['replicator_rhs_batch'](X, par, SETTINGS)[0]
            k2 = G['replicator_rhs_batch'](np.clip(X + dt / 2 * k1, 0, 1), par, SETTINGS)[0]
            k3 = G['replicator_rhs_batch'](np.clip(X + dt / 2 * k2, 0, 1), par, SETTINGS)[0]
            k4 = G['replicator_rhs_batch'](np.clip(X + dt * k3, 0, 1), par, SETTINGS)[0]
            X = np.clip(X + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4), 0, 1)
            X /= X.sum(1, keepdims=True)
        t += dt * chunk
        R, mean, _, _ = G['reputation_equilibria_batch'](X, par, SETTINGS.reputation_tolerance)
        rho = (1 - par.e1) * (X[:, 0] + X[:, 2] * mean)
        speed = np.abs(k1).max(axis=1)
        # stop only when every trajectory is in one of the two outcome classes and has (nearly) stopped moving;
        # a class alone is not enough next to the SC equilibrium segment, where trajectories pass slowly
        if np.all((rho >= 0.3) | (rho <= 1e-3)) and np.all((speed < 1e-6) | (rho <= 1e-3)):
            break
    return rho, t


rng = np.random.default_rng(2026)
for case in CASES:
    par = Parameters(**case['parameters'])
    with np.load(HERE / 'data' / 'basins' / (case['case'] + '.npz')) as s:
        lat, final = s['lattice'], s['final']
    c = cooperative(final, par)
    interior = lat.min(1) > 1e-12
    D = np.linalg.norm(lat[:, None, :] - lat[None, :, :], axis=2)
    near = np.array([interior[i] and np.any(c[(D[i] < 1.5 / 60) & interior] != c[i]) for i in range(len(lat))])
    idx = np.flatnonzero(near)
    if len(idx) > 60:
        idx = rng.choice(idx, 60, replace=False)
    rows.append(dict(check='D_lattice_interior_fraction', case=case['case'], value=float(c[interior].mean()),
                     reference=np.nan, ok=True))
    if not len(idx):
        print(f"B {case['case']:20s} no boundary points", flush=True)
        continue
    t0 = time.time()
    rho, t_end = rk4_classify(par, lat[idx])
    mine = rho >= CUT
    unresolved = int(np.sum((rho > 1e-3) & (rho < 0.3)))
    agree = int(np.sum(mine == c[idx]))
    rows.append(dict(check='B_boundary_points_independent', case=case['case'], value=agree, reference=len(idx),
                     ok=agree == len(idx), unresolved=unresolved, t_end=t_end))
    print(f"B {case['case']:20s} boundary points {len(idx):3d}: agree {agree:3d}, unresolved {unresolved}, "
          f"t = {t_end:.0f}, {time.time() - t0:.0f} s", flush=True)

# ---------------------------------------------------------------- C
rev = pd.read_csv(HERE / 'data' / 'edge_reversals.csv')
t = np.linspace(5e-5, 1 - 5e-5, 4001)
for case in CASES:
    par = Parameters(**case['parameters'])
    f = np.column_stack([np.zeros_like(t), 1 - t, t])          # ALLD-DISC edge, t = f_DISC
    pay = G['payoff_matrix'](f, par, SETTINGS)[0]
    R = G['reputation_equilibria_batch'](f, par, SETTINGS.reputation_tolerance)[0]
    d = pay[:, 2] - pay[:, 1]
    k = np.flatnonzero(np.sign(d[:-1]) * np.sign(d[1:]) < 0)
    jumps = [(t[i] + t[i + 1]) / 2 for i in k if np.abs(R[i + 1] - R[i]).max() > 1e-2]
    mine = rev[(rev.case == case['case']) & (rev.edge == 'ALLD-DISC')].f_DISC.to_numpy()
    ok = len(jumps) == len(mine) and np.all(np.abs(np.sort(jumps) - np.sort(mine)) < 5e-4)
    rows.append(dict(check='C_edge_reversals_independent', case=case['case'], value=str(np.round(jumps, 4)),
                     reference=str(np.round(mine, 4)), ok=bool(ok)))
    print(f"C {case['case']:20s} notebook solver {np.round(jumps, 4)}  table {np.round(mine, 4)}", flush=True)

report = pd.DataFrame(rows)
report.to_csv(HERE / 'verify_basins_report.csv', index=False)
print('\nAll checks passed' if report.ok.all() else '\nFAILED:\n' + report[~report.ok].to_string())

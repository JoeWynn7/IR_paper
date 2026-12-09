# Agent-based simulation of Fig. 3b–c (stand-alone)

Self-contained: nothing outside this folder is used. Start Jupyter in this folder and run
`ABM_simplex_standalone.ipynb` from top to bottom.

Conditions: SC (1,1), (2,0); SH (1,1), (3,0); SJ (1,1), (4,3); SS (1,1), (1,2); α = β = 1, e1 = e2 = 0.02,
b = 5, c = 1, N = 100, Fermi imitation with β = 10, 3 runs per starting point.

| file | content |
|---|---|
| `ABM_simplex_standalone.ipynb` | settings, replicator side, starting points, runs, intended cooperation, 8 single panels, 2 × 4 figure |
| `simplex_abm.py` | all functions used by the notebook |
| `abm_engine.py` | agent-based model (private records, Supplementary Note 6 events; pairwise imitation) |
| `irsim.c`, `irsim.py` | verified replicator engine; `irsim.py` differs from `verified/engine/irsim.py` only in that a failed compilation reports the compiler's message and tries `clang`, `gcc` after `cc` |
| `basin_shading.py` | smooth basin shading (same file as `figure3/basin_shading.py`) |
| `data/basins/`, `data/basins_refined/` | replicator basins (lattice 1/60, dt = 0.05) and refined boundary; copies of `figure3/data/` |
| `data/edge_reversals.csv` | flow reversals on the edges (from `figure3/data/edge_reversals.csv`, the 8 conditions) |
| `data/equilibria.csv` | equilibria of the 8 conditions from `verified/figure3_ed2-ed5_ed9/data/simplex_dynamics/equilibria.csv` |
| `data/starts.json` | starting points chosen from `data/basins/` (`simplex_abm.choose_starts`) |

Output: `results/<norm>_k1-<k1>_k2-<k2>_N-100/` (runs, summary, payoff cache, intended cooperation,
`panel.*`) and `results/figures/` (`panel_<norm>_<k1><k2>.*`, `figure_simplex_abm.*`).

Requirements: numpy, scipy, pandas, matplotlib, numba; a C compiler for the engine (macOS:
`xcode-select --install`). Without a compiler the figures can still be drawn from `data/` and existing
results, but runs and recomputation need the engine.

Notes
- The starting points come from the dt = 0.05 basins used for the shading. Two of them differ slightly from
  `abm_simulation/results/validation/initial_points_representative.json`, which was chosen from engine
  basins at the default time step: SH start 7 (0.1167, 0.7333, 0.15) → (0.1333, 0.7333, 0.1333) and
  SS start 1 (0.3667, 0.15, 0.4833) → (0.3833, 0.1333, 0.4833).
- Checks made before packaging (cloud copy of this folder, nothing outside it):
  - the engine compiles and loads;
  - the replicator residual at all saved equilibria is ≤ 5.2e-14, and the reputations agree with the saved
    ones to 1.9e-13;
  - recomputing one-step SC with `RECOMPUTE_REPLICATOR` reproduces the shipped basin and boundary exactly;
  - a test run of SC (1,1) with 1 run per start agrees with the replicator outcome in 10/10 runs.

  The full set of runs was not executed here.

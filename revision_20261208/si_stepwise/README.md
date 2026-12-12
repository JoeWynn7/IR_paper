# Extended Data Fig. (stepwise updating): stepwise updating preserves the effects of asymmetric inertia

Self-contained. Open `Extended_Data_Figure_Stepwise.ipynb` in this folder and run all cells.
With the saved data in `data/` the figure is drawn in under a minute; `RECOMPUTE = True` regenerates all data
(about 20-25 min). Dependencies: NumPy, pandas, SciPy, Matplotlib, Numba, and a C compiler (`irsim.c` is
compiled on first use into `libirsim_step.so`; on macOS install the Xcode command line tools if needed).

## Files

| File | Content |
|---|---|
| `irsim.c`, `irsim.py` | verified engine of the manuscript plus one model parameter, `p[11]`: 0 = direct reset (unchanged code path), 1 = stepwise updating (map of Supplementary Note "An alternative implementation with stepwise updating") |
| `basin_shading.py` | smooth basin boundaries (copied from the Figure 3 folder) |
| `recognition_sim.py` | verified finite-population simulator (Fig. 2 / ED Fig. 1) plus stepwise transition tables |
| `Extended_Data_Figure_Stepwise.ipynb` | checks, data, figure |
| `data/recognition.csv`, `data/meanfield_reputations.csv` | reputations at equal frequencies: 30 simulation runs per condition (N = 150) and mean field |
| `data/verified_recognition_raw.csv` | verified ED Fig. 1 replicates, used to check the simulator |
| `data/summary.csv` | mean realized cooperation and cooperative basin over 512 starts, 16 conditions |
| `data/equilibria.csv`, `data/intended_cooperation_top_equilibrium.csv` | equilibria of the selected pairs under both updates |
| `data/fields/`, `data/basins/` | vector fields, equilibria, basins of the stepwise panels |
| `figures/` | combined figure, single panels (no titles, labels or tick numbers), legend |

## Checks run by the notebook

1. Both reputation maps equal the stationary readout of the record's Markov chain (300 random cases).
2. Direct reset and stepwise updating coincide when k1, k2 <= 1 (as stated in the Supplementary Note).
3. Engine reputations (C) equal an independent Python relaxation for both updates (200 compositions x 8 conditions).
4. The direct-reset conditions reproduce the verified cooperative-start counts of Fig. 3 (12 conditions).

## Panels

- a: left empty (two slots wide) for the model schematic.
- b: separation Δg against disagreement d̄ at equal frequencies (simulation means, 30 runs, N = 150), arrows from
  direct reset to stepwise; shaded: selection criteria of Fig. 2 (Δg >= 0.8 holds throughout the range shown,
  d̄ <= 0.1). Mean-field values: data/meanfield_reputations.csv (within 0.002 of the simulations).
- c: cooperative basin ω_C over 512 starts.
- d: strategy dynamics with stepwise updating at the selected pairs.

| Norm | Δg direct / stepwise (sim) | d̄ direct / stepwise (sim) | ω_C direct / stepwise | ρ̄ direct / stepwise |
|---|---|---|---|---|
| SC (2,0) | 0.920 / 0.916 | 0.064 / 0.069 | 0.883 / 0.873 | 0.865 / 0.856 |
| SH (3,0) | 0.906 / 0.895 | 0.069 / 0.085 | 0.705 / 0.672 | 0.691 / 0.658 |
| SJ (4,3) | 0.881 / 0.867 | 0.081 / 0.096 | 0.713 / 0.676 | 0.699 / 0.662 |
| SS (1,2) | 0.917 / 0.907 | 0.056 / 0.062 | 0.760 / 0.756 | 0.741 / 0.737 |

Intended cooperation at the stable equilibrium nearest DISC, direct / stepwise: SC 0.99994 / 0.99994, SH 0.999998 /
0.999997, SJ 1.0000 / 1.0000, SS 0.99522 / 0.99518.

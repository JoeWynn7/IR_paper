# Supplementary Fig. (stepwise updating): the form of inertia does not matter, its presence and asymmetry do

Self-contained. Open `Supplementary_Figure_Stepwise.ipynb` in this folder and run all cells.
With the saved data in `data/` the figure is drawn in under a minute; `RECOMPUTE = True` regenerates all data
(about 15-20 min). Dependencies: NumPy, pandas, SciPy, Matplotlib, Numba, and a C compiler (`irsim.c` is
compiled on first use into `libirsim_step.so`; on macOS install the Xcode command line tools if needed).

## Files

| File | Content |
|---|---|
| `irsim.c`, `irsim.py` | verified engine of the manuscript plus one model parameter, `p[11]`: 0 = direct reset (unchanged code path), 1 = stepwise updating (map of Supplementary Note "An alternative implementation with stepwise updating") |
| `basin_shading.py` | smooth basin boundaries (copied from the Figure 3 folder) |
| `Supplementary_Figure_Stepwise.ipynb` | checks, data, figure |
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

- a: direct reset vs stepwise on the warning path (recovery path analogous).
- b: mean realized cooperation and cooperative basin over 512 area-uniform starts: without inertia, symmetric
  one-step (identical for both updates), selected pairs with direct reset and with stepwise updating.
- c: strategy dynamics with stepwise updating at the selected pairs; shading = cooperative basin.

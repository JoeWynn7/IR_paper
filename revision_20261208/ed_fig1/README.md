# Extended Data Fig. 1 (revised)

Self-contained: run `Extended_Data_Figure1.ipynb` from this folder (a few seconds). `verify_ed_fig1.py`
re-checks every number in the figure (about 10 min); its output is `verification_report.txt`.

| panel | content | data |
|---|---|---|
| a–d | simulated vs mean-field good reputation of DISC, ALLC and ALLD at equal strategy frequencies, without inertia (open grey), (1,1) (blue) and the selected depth pair (orange) | simulation: mean of 30 runs, N = 150, `data/recognition_summary.csv`; mean field: verified engine from all-good reputations, `data/meanfield_reputations.csv` (written by the notebook) |
| e–h | pair selected for each pair of criteria; orange = default pair, outlined = default criteria | `data/threshold_sensitivity.csv`, `data/selected_architectures.csv` |

Files
- `data/recognition_raw.csv`, `recognition_summary.csv`, `threshold_sensitivity.csv`, `selected_architectures.csv`,
  `sampling_windows.csv`: copies of `verified/figure2_ed1/data/extended_data_figure1/`.
- `irsim.c`, `irsim.py`: verified engine (`irsim.py` adds compiler messages only).
- `recognition_sim.py`: the simulator of the verified ED1 notebook (cell 4 verbatim) and its replicate function,
  used by the verification.
- `abm_engine.py`: the separately written agent-based model of the evolutionary simulations, used by the
  verification as an independent simulator.

Checks in `verify_ed_fig1.py`
- A: the summary is the mean of the 30 replicates (196 conditions).
- B: the 12 conditions of a–d, 30 replicates each, regenerated with the verified simulator and the same seeds.
- C: the same 12 conditions with the independent simulator (10 replicates).
- D: an independent mean-field solver (closed-form reputation map, RK4 relaxation) compared with the engine for
  all 196 conditions, from all-good and from all-bad reputations.
- E: the 25 × 2 × 4 selections of e–h and the four default pairs recomputed from the summary.

Replaces the earlier panels a–d (Δg against d̄, the same 196 conditions as Fig. 2e–h) and Supplementary
Fig. S1 (`finite_infinite_validation.pdf`, for which no code or data are in the repository).

# Extended Data Fig. 1 (revised)

`Extended_Data_Figure1.ipynb`, run from this folder, draws the figure from the files here only.

- a–d: good reputations of DISC, ALLC and ALLD at equal strategy frequencies, without inertia, with (1,1)
  and with the selected depth pair. Symbols: individual-based simulations (mean of 30 runs, N = 150;
  `data/recognition_summary.csv`, copied from `verified/figure2_ed1/data/extended_data_figure1/`).
  Bars: mean-field stationary reputations from all-good initial reputations, computed in the notebook with
  the verified engine (`irsim.c`, `irsim.py`; `irsim.py` only adds compiler messages) and saved as
  `data/meanfield_reputations.csv` (all 196 conditions, also from all-bad initial reputations).
- e–h: threshold sensitivity (`data/threshold_sensitivity.csv`, `data/selected_architectures.csv`, same
  source), drawn with the unchanged plotting code of `verified/figure2_ed1/Extended_Data_Figure1.ipynb`.

Replaces the earlier panels a–d (Δg against d̄, the same 196 conditions as Fig. 2e–h) and Supplementary
Fig. S1 (`finite_infinite_validation.pdf`, for which no code or data are in the repository).

Output: `figures/Extended_Data_Figure1_combined.{pdf,svg,png}` and `figures/panel_<a-h>_<norm>.*`.

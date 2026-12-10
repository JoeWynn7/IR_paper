# Extended Data Fig. 7 (replacement): what the norms put into reputations, and where inertia is placed

Self-contained: run `Extended_Data_Figure7.ipynb` from this folder (under a minute). Mean-field reputations at equal
strategy frequencies, e1 = e2 = 0.02, alpha = beta = 1, verified engine (`irsim.c`, `irsim.py`).

Norm family: p = P(+ | helping a recipient regarded as bad), q = P(+ | refusing a recipient regarded as bad);
SC = (1,0), SH = (0,0), SJ = (0,1), SS = (1,1). 51 x 51 norms, total depths K = 3, 5, 7.

- a: the four norms; shaded prescriptions mislead (blue: cooperator condemned; brown: ALLD approved).
- b: inputs at accurate reputations, before any evolution: E- = P(cooperator condemned), E+ = P(ALLD approved).
- c: filter prediction: allocation maximizing Δr at K = 5 with assessment probabilities held at accurate reputations.
- d: stationary optimum: allocation maximizing Δr at the stationary reputations of each allocation.
- e: d − c in warning states.

Results (also printed by the notebook):

| K | direction predicted by E+ vs E- | by the filter | filter exact | optimum has more / equal / fewer warning states |
|---|---|---|---|---|
| 3 | 0.67 | 0.68 | 0.57 | 1120 / 1481 / 0 |
| 5 | 0.82 | 0.86 | 0.79 | 557 / 2044 / 0 |
| 7 | 0.88 | 0.94 | 0.90 | 252 / 2349 / 0 |

Four norms (filter -> optimum k1): SC 2->2, 4->4, 6->6; SH 3->3, 4->4, 6->6; SJ 1->2, 2->3, 3->4; SS 1->1, 1->1, 2->2
(K = 3, 5, 7). Check: R(u(r*)) reproduces the engine's stationary reputations to 1e-12.
"Optimum" here is the allocation with the largest mean-field Δr at fixed K, not the simulation-based selection of Fig. 2.

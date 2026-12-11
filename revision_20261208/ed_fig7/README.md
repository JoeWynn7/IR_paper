# Extended Data Fig. 7 (replacement): why each norm places inertia where it does

Self-contained: run `Extended_Data_Figure7.ipynb` from this folder (under a minute). Mean-field reputations at equal
strategy frequencies, e1 = e2 = 0.02, alpha = beta = 1, start from all good, verified engine (`irsim.c`, `irsim.py`).

- a: the four norms; shaded prescriptions mislead (blue: cooperative act condemned; brown: ALLD approved).
- b: inputs, before inertia: E- = P(cooperator condemned), E+ = P(ALLD approved). Solid: cooperators regarded as good;
  light: cooperators regarded as good half the time (r_ALLC = r_DISC = 0.5, r_ALLD = 0).
- c-f: separation Δr for every allocation at K = 7. Grey: inputs of b held at accurate reputations (reputation map only).
  Blue: stationary reputations. Shading: ALLC or DISC has stationary reputation < 0.5. Triangles: best allocation.
- g: 2,601 norms (51 x 51 grid in p, q), K = 3, 5, 7: stationary optimum vs fixed-input prediction.

| Norm | E- (half) | E+ (half) | shaded k1 at K=7 | best k1 fixed inputs / stationary |
|---|---|---|---|---|
| SC | 0.196 (0.353) | 0.020 (0.020) | 0-3 | 6 / 6 |
| SH | 0.353 (0.745) | 0.020 (0.020) | 0-4 | 6 / 6 |
| SJ | 0.190 (0.497) | 0.340 (0.660) | 0-3 | 3 / 4 |
| SS | 0.033 (0.105) | 0.340 (0.660) | 0 | 2 / 2 |

| K | same | more warning states | fewer | direction agreement of fixed-input prediction |
|---|---|---|---|---|
| 3 | 1481 | 1120 | 0 | 0.68 |
| 5 | 2044 | 557 | 0 | 0.86 |
| 7 | 2349 | 252 | 0 | 0.94 |

"Best" = largest mean-field Δr at fixed K, not the simulation-based selection rule of Fig. 2 (the SJ optimum at K = 7,
(4,3), coincides with the selected pair). Check: R(u(r*)) reproduces the engine's stationary reputations to 1e-12.

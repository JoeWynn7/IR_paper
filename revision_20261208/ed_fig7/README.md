# Extended Data Fig. 7 (replacement): why each norm places inertia where it does

Self-contained: run `Extended_Data_Figure7.ipynb` from this folder (under a minute). Mean-field reputations at equal
strategy frequencies, e1 = e2 = 0.02, alpha = beta = 1, start from all good, verified engine (`irsim.c`, `irsim.py`).

- a: the four norms; shaded prescriptions mislead (blue: cooperative act condemned; brown: ALLD approved).
- b: E- = P(cooperator condemned), E+ = P(ALLD approved), no inertia involved. Narrow dark: accurate reputations.
  Wide light: once the misjudgement has spread to half of the group concerned (E-: r_ALLC = r_DISC = 0.5;
  E+: r_ALLD = 0.5). Light above dark: the misjudgement feeds itself; below: it corrects itself.
- c-f: every allocation of K = 1-8. Grey cell: ALLC or DISC has stationary reputation < 0.5. Open circle: largest Δr with
  the assessment probabilities held at accurate reputations (reputation map only). Blue dot: largest Δr at stationary
  reputations (verified engine). Black square: pair used in the main text (each equals the blue dot at its K).
- g: 2,601 norms (51 x 51 grid in p, q), K = 3, 5, 7: share where the blue dot equals the open circle / lies higher.

| Norm | E- (coop half) | E+ (ALLD half) | best k1, fixed / stationary, K = 1..8 |
|---|---|---|---|
| SC | 0.196 (0.353) | 0.020 (0.020) | 1/1 2/2 2/2 3/3 4/4 5/5 6/6 6/6 |
| SH | 0.353 (0.745) | 0.020 (0.020) | 1/1 2/2 3/3 3/4 4/4 5/5 6/6 6/6 |
| SJ | 0.190 (0.497) | 0.340 (0.180) | 0/1 1/2 1/2 2/3 2/3 3/3 3/4 4/4 |
| SS | 0.033 (0.105) | 0.340 (0.180) | 0/0 0/1 1/1 1/1 1/1 1/1 2/2 2/2 |

| K | same | more warning states | fewer |
|---|---|---|---|
| 3 | 1481 | 1120 | 0 |
| 5 | 2044 | 557 | 0 |
| 7 | 2349 | 252 | 0 |

"Best" = largest mean-field Δr at fixed K, not the simulation-based selection rule of Fig. 2; the four main-text pairs
nevertheless coincide with the stationary best at their own K. At K = 1 every Shunning allocation is grey.
Check: R(u(r*)) reproduces the engine's stationary reputations to 1e-12.

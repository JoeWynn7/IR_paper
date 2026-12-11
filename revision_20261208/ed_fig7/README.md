# Extended Data Fig. 7 (replacement): inertia is placed where a norm's reputations fail

Self-contained: run `Extended_Data_Figure7.ipynb` from this folder (about a minute). Mean-field reputations at equal
strategy frequencies, e1 = e2 = 0.02, alpha = beta = 1, start from all good, verified engine (`irsim.c`, `irsim.py`).

Logic: warning states (k1) guard against cooperative individuals being regarded as bad; recovery states (k2) guard
against defectors being regarded as good. Each norm produces its own mix of the two errors, and inertia is placed
against the larger one.

- a: norm table; blue = a cooperative act assessed negatively, orange = ALLD's refusal assessed positively.
- b: errors without inertia (k1 = k2 = 0): F- = 1 - (r_ALLC + r_DISC)/2, F+ = r_ALLD.
- c: depth pairs selected in Fig. 2.
- d: share F-/(F- + F+) for 51 x 51 norms (p, q).
- e: k1/K of the allocation maximizing Δr = (r_ALLC + r_DISC)/2 - r_ALLD at K = 5 (stationary reputations).
- f: share of norms in which sign(F- - F+) gives the direction of the best allocation, odd K.

| Norm | r_ALLC, r_ALLD, r_DISC without inertia | F- | F+ | selected pair |
|---|---|---|---|---|
| SC | 0.961, 0.020, 0.477 | 0.28 | 0.02 | (2,0) |
| SH | 0.048, 0.020, 0.021 | 0.97 | 0.02 | (3,0) |
| SJ | 0.500, 0.500, 0.500 | 0.50 | 0.50 | (4,3) |
| SS | 0.966, 0.302, 0.850 | 0.09 | 0.30 | (1,2) |

Each selected pair is also the Δr-maximizing allocation at its own K.

| K | direction agreement | predicted strictness, best is tolerance | predicted tolerance, best is strictness | corr(share, k1/K) |
|---|---|---|---|---|
| 1 | 0.71 | 754 | 0 | 0.19 |
| 3 | 0.84 | 408 | 0 | 0.75 |
| 5 | 0.94 | 82 | 67 | 0.90 |
| 7 | 0.91 | 39 | 185 | 0.93 |

Misses lie near F- = F+ (median |F- - F+| 0.02-0.08 for misses vs 0.15-0.21 for hits). At K = 1 the single state goes
to warning more often than predicted.

Stern judging at K = 7 (`data/stern_judging_K7.csv`): (3,4) leaves ALLC at 0.17 and Δr = -0.15; (4,3) gives Δr = 0.88.

Caveats: "best" = largest mean-field Δr at fixed K (a reputation statistic, like the Fig. 2 selection), not mean
cooperation from evolutionary dynamics (Fig. 4); equal strategy frequencies; F computed at no inertia from all-good start.
`main_text_proposal.md` holds proposed manuscript text and caption (not yet inserted).

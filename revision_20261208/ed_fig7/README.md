# Extended Data Fig. 7 (replacement): which norms favour slower recovery than loss of good standing

Self-contained: run `Extended_Data_Figure7.ipynb` from this folder (about two minutes). Mean-field reputations at equal
strategy frequencies, e1 = e2 = 0.02, alpha = beta = 1, start from all good, verified engine (`irsim.c`, `irsim.py`).
Norm family (p, q) = probabilities that helping / refusing a recipient regarded as bad is assessed positively;
101 x 101 grid; corners SC (1,0), SH (0,0), SJ (0,1), SS (1,1).

- a: colour = share of errors without inertia that falls on cooperative individuals, F-/(F- + F+),
  F- = 1 - (r_ALLC + r_DISC)/2, F+ = r_ALLD. Black: F- = F+. Dashed: for K = 3, 5, 7, boundary beyond which the
  allocation maximizing Δr = (r_ALLC + r_DISC)/2 - r_ALLD has k2 > k1. Thick right edge = transect of b.
- b: SJ -> SS (q = 1). Top: F-, F+ without inertia. Bottom: best k1/K for K = 3, 5, 7 (shaded: k2 > k1).

| K | norms with k2 > k1 favoured | of which F- > F+ | max share in that region | switch on SJ->SS at p = |
|---|---|---|---|---|
| 3 | 1424 / 10201 | 0 | 0.44 | 0.54 |
| 5 | 2971 / 10201 | 259 | 0.53 | 0.26 |
| 7 | 3623 / 10201 | 730 | 0.56 | 0.15 |

Four norms: share 0.93 (SC), 0.98 (SH), 0.50 (SJ), 0.23 (SS); best k1 at K = 3, 5, 7: SC 2,4,6; SH 3,4,6; SJ 2,3,4; SS 1,1,2.

Reading: k2 > k1 is favoured only where defectors being regarded as good is the larger (or, at K >= 5, nearly equal)
error without inertia. The region grows with K towards the equal-error line; at small K tolerance is favoured even
where defectors' errors dominate. SJ lies on the equal-error line and favours k1 >= k2 at every K shown.

Caveat: "best" = largest mean-field Δr at fixed K (reputation statistic, like the Fig. 2 selection), not mean
cooperation from evolutionary dynamics (Fig. 4). Proposed manuscript text: `main_text_proposal.md`.

# Extended Data Fig. 7 (replacement): which norms favour slower recovery than loss of good standing

Self-contained: run `Extended_Data_Figure7.ipynb` from this folder (about two minutes). Mean-field reputations at equal
strategy frequencies, e1 = e2 = 0.02, alpha = beta = 1, start from all good, verified engine (`irsim.c`, `irsim.py`).
Norm family (p, q) = probabilities that helping / refusing a recipient regarded as bad is assessed positively;
101 x 101 grid; corners SC (1,0), SH (0,0), SJ (0,1), SS (1,1).

- a: share of errors without inertia on cooperators, F-/(F- + F+), F- = 1 - (r_ALLC + r_DISC)/2, F+ = r_ALLD
  (continuous, Fig. 4 colours); black line F- = F+.
- b-d: favoured allocation (largest Δr = (r_ALLC + r_DISC)/2 - r_ALLD) at K = 3, 5, 7: k1 > k2 (blue) or k2 > k1
  (orange). Black line = boundary of a.

| K | norms with k2 > k1 favoured | of which F- > F+ | max share F-/(F-+F+) there | direction matches a |
|---|---|---|---|---|
| 3 | 1424 / 10201 | 0 | 0.44 | 0.84 |
| 5 | 2971 / 10201 | 259 | 0.53 | 0.94 |
| 7 | 3623 / 10201 | 730 | 0.56 | 0.92 |

Four norms: share 0.93 (SC), 0.98 (SH), 0.50 (SJ), 0.23 (SS); best k1 at K = 3, 5, 7: SC 2,4,6; SH 3,4,6; SJ 2,3,4; SS 1,1,2.

Reading: k2 > k1 is favoured only where defectors being regarded as good is the larger (or, at K >= 5, nearly equal)
error without inertia. The region grows with K towards the equal-error line; at small K tolerance is favoured even
where defectors' errors dominate. SJ lies on the equal-error line and favours k1 >= k2 at every K shown.

Caveat: "best" = largest mean-field Δr at fixed K (reputation statistic, like the Fig. 2 selection), not mean
cooperation from evolutionary dynamics (Fig. 4). Proposed manuscript text: `main_text_proposal.md`.

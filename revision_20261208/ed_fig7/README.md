# Extended Data Fig. 7 (replacement): inertia goes where assessments are least reliable

Self-contained: run `Extended_Data_Figure7.ipynb` from this folder (seconds). Mean-field values at equal strategy
frequencies, e1 = e2 = 0.02, alpha = beta = 1, verified engine (`irsim.c`, `irsim.py`).

Reliability of an assessment = probability that it points to the right type: a negative assessment concerns ALLD,
a positive assessment concerns ALLC or DISC (Bayes over the three equally frequent strategies).

- a: both reliabilities at accurate reputations (ALLC, DISC regarded as good; ALLD as bad), selected pairs on top.
- b: the same as a plane with the diagonal; filled = accurate reputations, open = stationary state of the selected pair.
- c–f: every allocation at the selected total depth; bars = loss 1 − Δr with the assessments of the selected pair
  (cooperators regarded as bad + ALLD regarded as good); line = loss at the stationary state of each allocation.

| norm | negative reliable | positive reliable | less reliable | selected |
|---|---|---|---|---|
| SC | 0.714 | 0.988 | negative | (2,0) |
| SH | 0.581 | 0.985 | negative | (3,0) |
| SJ | 0.635 | 0.827 | negative | (4,3) |
| SS | 0.910 | 0.851 | positive | (1,2) |

At the stationary state of the selected pairs: SC 0.717/0.988, SH 0.580/0.985, SJ 0.614/0.833, SS 0.879/0.856.
At the stationary state without inertia SS is reversed (0.792/0.857): the rule refers to the near-accurate state
that inertia maintains. The rule predicts the direction (k1 > k2 or k2 > k1), not the integers.

Check in the notebook: R(u(r*)) reproduces the engine's stationary reputations to 1e-12 (4 norms x 64 depth pairs).
Files: `data/assessment_reliability.csv`, `data/allocation_loss.csv`; single panels and legends in `figures/`;
`response_Christian_draft.md`.

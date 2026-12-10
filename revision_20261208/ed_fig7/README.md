# Extended Data Fig. 7 (replacement): why tolerance usually pays and strictness pays only under Simple Standing

Self-contained: run `Extended_Data_Figure7.ipynb` from this folder (seconds). Mean-field calculations at equal
strategy frequencies, e1 = e2 = 0.02, alpha = beta = 1, with the verified engine (`irsim.c`, `irsim.py`).

- a–d: probability that ALLC or DISC receives a negative assessment and that ALLD receives a positive one, as a
  function of the reputation x of cooperative individuals (ALLD regarded as bad). Level at x = 1: unreliability of
  each kind of assessment when reputations are accurate. Slope: feedback of reputations on assessments.
- e–h: every allocation at the total depth of the selected pair. Bars: reputational loss 1 − Δr with the assessment
  probabilities held at the selected stationary state (open loop), split into cooperators regarded as bad and ALLD
  regarded as good. Line: loss at the actual stationary state (closed loop). Shaded: selected pair.

Check in the notebook: R(u(r*)) reproduces the engine's stationary reputations to 1e-12 (4 norms x 64 depth pairs).
Numbers: `data/assessment_information.csv`, `data/allocation_loss.csv`. Single panels without titles, labels or
tick numbers, and the two legends, are in `figures/`. `response_Christian_draft.md`: draft answer to the reviewer.
Replaces the earlier ED Fig. 7 (ρ̄ over the k1–k2 plane, which repeats Fig. 4).

# Finite-population validation of Fig. 3 (agent-based model)

One condition per run. Files:

- `abm_engine.py` — the model (numba). Reputation events follow Supplementary Note 6 exactly: donor and recipient drawn at random, observer drawn from the DISC individuals (may coincide with either), a DISC donor and the observer each sample an independent image from their own record with probability σ(ℓ), implementation error e1, assessment error e2, then only the observer's record of the donor changes. Records use the **direct-reset** rule on both paths (Supplementary Table S2); `k1` and `k2` may be 0.
- `run_condition.py` — trajectories, the ALLC–DISC edge test and the figure for one condition.
- `results/<condition>/` — outputs (`trajectories.csv`, `trajectory_summary.csv`, `composition_payoffs.csv`, `edge_payoff_difference.csv`, `figure.pdf`, `config.json`).

## Design: strict separation of timescales

As in the Methods (payoffs evaluated with the stationary reputations at every composition, reputations relaxed from all-good) and as in Hilbe et al. 2018 (SI Sec. 2.2, Eq. 20) and Schmid et al. 2023:

1. **Composition payoffs.** For a composition n = (n_ALLC, n_ALLD, n_DISC), all records start in G; after `burnin_sweeps` (default 100) the strategy-mean expected payoffs are averaged over `sample_sweeps` (default 300). One sweep = n_DISC·N events, so each record is updated once per sweep on average. Expected payoffs: individual i helps j with probability 1−e1 (ALLC), 0 (ALLD) or (1−e1)σ(L_ij) (DISC); π_i = [b Σ_{j≠i} χ_ji − c Σ_{j≠i} χ_ij]/(N−1).
2. **Strategy dynamics.** Pairwise comparison on compositions: a learner of strategy i (prob. n_i/N) and a role model of strategy j among the other N−1 individuals (prob. n_j/(N−1)); switch with probability 1/(1+exp[−ω(π_j−π_i)]); no mutation. Each composition's payoffs are computed once and cached, so revisiting a composition (slow drift near the ALLC–DISC edge) costs nothing.
3. A trajectory stops at fixation, when ALLD goes extinct (afterwards it can only drift along the ALLC–DISC edge, where payoff differences are of order 10⁻³–10⁻⁴), or after `max_updates`.

The earlier notebook (`ABM_ceshi2.ipynb`) differed in four ways: the warning path used stepwise rather than direct reset; k1, k2 ≥ 1 was required; images were drawn once at each update and reused rather than sampled at each consultation (no effect when α, β ∈ {0, 1}); and reputations were restarted and re-equilibrated before every single strategy update, which made it slow.

## ALLC–DISC edge test

On the ALLC–DISC edge the replicator equilibrium is set by the sign of Π_ALLC − Π_DISC. `run_edge_test` measures it at fixed compositions (no strategy updating; 8 independent runs of 2,000 sweeps each; 95% CI across runs) and compares it with the mean field, once with infinite-N payoffs (Methods Eq. 10) and once with the payoffs over the other N−1 individuals used in the simulation. With N = 100 and ω = 1 the selection on this edge is far weaker than drift, so trajectories are not expected to settle at the edge equilibrium; the edge test checks the selection gradient instead.

## Usage

```bash
pip install numba numpy scipy pandas matplotlib
python run_condition.py --norm SS --k1 1 --k2 2 --edge     # about 8 min on 2 cores
python run_condition.py --norm SJ --k1 1 --k2 1
```

Mean-field trajectories in the figure are integrated on the verified replicator fields in `../../verified/figure3_ed2-ed5_ed9/data/simplex_dynamics/` (available for the eight Fig. 3b–c conditions).

## Results so far

### SS, (k1, k2) = (1, 2), α = β = 1, N = 100, ω = 1 (`results/SS_k1-1_k2-2_a-1_b-1_N-100_w-1/`)

- Engine check at fixed composition (N = 150; equal frequencies, and 10/10/130): stationary reputations agree with the mean field to within 0.003 for SJ (4,3) and SS (1,2), and within 0.01 for SJ (1,1), where at equal frequencies both lie on the low branch near 0.5.
- Trajectories (8 starts × 3 replicates): 23 of 24 end where the mean-field trajectory from the same start ends (ALLC–DISC edge or ALLD). The exception is a replicate from (ALLC, ALLD, DISC) = (0.40, 0.40, 0.20), which fixed at ALLD; the other two replicates from that start reached the edge.
- Edge test: the simulated Π_ALLC − Π_DISC changes sign between f_ALLC = 0.20 and 0.25 (linear interpolation 0.23). The mean field places the zero at 0.197 (infinite N) and 0.164 (payoffs over N−1 others). The simulated difference lies above the finite-N mean field by about 4–7 × 10⁻⁴ for 0.05 ≤ f_ALLC ≤ 0.3 (1.5 × 10⁻³ at f_ALLC = 0.01), beyond the 95% CIs, and by 2.5 × 10⁻⁴ at f_ALLC = 0.5; its source (correlations between private records neglected by assumption A1, or other finite-N effects) has not been examined yet.

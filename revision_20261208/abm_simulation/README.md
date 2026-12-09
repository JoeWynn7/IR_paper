# Finite-population validation of Fig. 3 (agent-based model)

Files:

- `abm_engine.py` — the model (numba).
- `validate_engine.py` — checks of the reputation layer against the mean field (run first).
- `ABM_simplex_simulation.ipynb` — **notebook for one condition at a time**: starting points, runs, agreement with the replicator outcome, agent-based intended cooperation at the stable cooperative state (N = 50, 100, 200), panel and 2 × 4 figure. Uses the functions of `run_simplex.py`.
- `run_simplex.py` — **the supplementary simplex figure** (Fig. 3b–c counterparts): one condition per call (`--norm SJ --k1 4 --k2 3`), then `--figure` draws all eight panels into `results/simplex/figure_simplex.pdf`; `run_edge` runs from the ALLC–DISC edge (Simple Standing).
- `run_condition.py` — the earlier check with the local update process (exact replicator limit, noisy paths); kept for the Stern Judging comparison in `results/SJ_*_local/`.
- `results/validation/` — output of `validate_engine.py`, basin maps of every verified grid point (`basins_<case>.npz`), starting points (`initial_points_simplex.json`; `initial_points.json` for the local-update runs).
- `results/simplex/<condition>/` — output of `run_simplex.py` (`trajectories.csv`, `trajectory_summary.csv`, `composition_payoffs.csv`, `config.json`); `results/simplex/edge/` — edge runs.

## What the simulation is

The simulation is the finite-population version of the model in the Methods, with no ingredient the model does not have.

**Reputation layer (fixed composition).** N individuals; every DISC individual holds a latent record of every individual, itself included, all starting in G (all-good, as in the Methods). Each event follows Supplementary Note 6: a donor and a distinct recipient are drawn at random, an observer is drawn from the DISC individuals (it may coincide with either); a DISC donor and the observer each sample an independent image from their own record with probability σ(ℓ) (Eq. 6); intended cooperation fails with probability e1; the observer applies the norm to the realized action and its own image of the recipient, and the assessment is reversed with probability e2; only the observer's record of the donor changes, by the direct-reset transitions of Supplementary Table S2 (k1 = 0 or k2 = 0 allowed). One sweep = n_DISC·N events (each record updated once on average). After 100 burn-in sweeps, strategy-mean expected payoffs are averaged over 300 sweeps: individual i helps j with probability 1−e1 (ALLC), 0 (ALLD) or (1−e1)σ(L_ij) (DISC), and π_i = [b Σ_{j≠i} χ_ji − c Σ_{j≠i} χ_ij]/(N−1).

**Strategy layer (separation of timescales).** As in the Methods, payoffs at each composition are those of the stationary reputations at that composition, relaxed from all-good: each composition is simulated independently, once, and its payoffs are cached. Strategies change by the **local update process** (Traulsen, Claussen & Hauert 2005, Phys. Rev. Lett. 95, 238701): a learner of strategy i (prob. n_i/N) compares itself with a role model of strategy j among the other N−1 individuals (prob. n_j/(N−1)) and switches with probability 1/2 + ω(π_j − π_i)/(2Δπ_max), with Δπ_max = (1−e1)(b+c) and ω = 1. For N → ∞ this process gives the replicator equation of the main text, dx_i/dt ∝ x_i(Π_i − Π̄). The Fermi rule (`rule="fermi"`) has the same equilibria but a different deterministic flow unless ω is small, so it is not used for comparison with Fig. 3. No mutation; a trajectory stops at fixation, when ALLD goes extinct (afterwards it can only drift along the ALLC–DISC edge, where payoff differences are of order 10⁻³ or less), or after 2×10⁶ updates.

**Two chains per condition.** Each condition is run twice with the same random seeds: with payoffs from the mean-field stationary reputations (`MeanFieldPayoffs`) and with payoffs from simulated private reputations (`ReputationModel`). The first isolates demographic noise in a population of N; the difference between the two isolates the effect of simulating private reputations in place of the mean-field closure. Both are compared with the deterministic replicator trajectory from the same start, integrated on the verified Fig. 3 field (`../../verified/figure3_ed2-ed5_ed9/data/simplex_dynamics/`).

**Starting points.** `choose_initial_points(norm)` classifies every point of a 0.05 grid by where its replicator trajectory ends under symmetric one-step inertia and under the selected depth pair, keeps the points whose neighbours within 0.1 (max-norm) have the same outcomes in both conditions, and picks, spread out, three that are cooperative under both depth pairs, three that are cooperative only under the selected pair, and two that go to ALLD under both. The same points are used for both depth pairs of a norm.

The first notebook (`ABM_ceshi2.ipynb`) differed in five ways: stepwise rather than direct reset on the warning path; k1, k2 ≥ 1 required; images drawn once at each update and reused rather than sampled at each consultation (no effect when α, β ∈ {0, 1}); the Fermi update rule; and reputations restarted and re-equilibrated before every single strategy update, which made it slow.

## Usage

```bash
pip install numba numpy scipy pandas matplotlib
python validate_engine.py                        # ~3 min
python run_condition.py --norm SJ --k1 4 --k2 3   # minutes; reads results/validation/initial_points.json
python run_condition.py --norm SJ --k1 1 --k2 1
```

## Results

### 1. Reputation layer (`results/validation/`)

- **Record, exact test.** A record fed i.i.d. assessments (positive with probability u) spends a fraction R(u) of time regarded as good (Eq. 7). For 8 architectures ((0,0), (1,1), (2,0), (3,0), (4,3), (1,2), (4,3) with α = 0.8, (1,1) with α = β = 0.5) and u ∈ {0.05, 0.3, 0.5, 0.7, 0.95, 0.99}, the simulated average (4×10⁶ steps) differs from R(u) by at most 1.2×10⁻³, within Monte Carlo error. → `record_iid_test.csv`
- **Population at fixed composition.** SC, SH, SJ, each with (1,1) and the selected pair; compositions (ALLC, ALLD, DISC) = (1/3, 1/3, 1/3), (0.1, 0.1, 0.8), (0.2, 0.6, 0.2); N = 100, 200, 400; compared with the mean field at the same composition (payoffs over the other N−1). Largest deviation of a reputation over all 18 cases: 0.020 (N = 100), 0.012 (N = 200), 0.007 (N = 400); median 0.002, 0.0006, 0.0008. Largest payoff deviation: 0.019, 0.009, 0.006. Deviations shrink with N, as expected for finite-N effects neglected by the mean field (a donor is never its own recipient; observer and donor or recipient can coincide; correlations among records); the largest remaining ones are for SH (3,0) and SJ (1,1) and (4,3) at (0.2, 0.6, 0.2). → `fixed_composition_test.csv`, `fixed_composition_summary.csv`

### 2. Stern Judging (`results/SJ_k1-*_k2-*_a-1_b-1_N-100_w-1_local/`)

Starting points (ALLC, ALLD, DISC): cooperative under both (0.15, 0.05, 0.80), (0.25, 0.05, 0.70), (0.05, 0.05, 0.90); cooperative only under (4,3) (0.20, 0.40, 0.40), (0.50, 0.25, 0.25), (0.05, 0.35, 0.60); ALLD under both (0.20, 0.75, 0.05), (0.40, 0.55, 0.05). N = 100, 3 replicates per start.

| Depth pair | Agreement with replicator, mean-field payoffs | Agreement, simulated reputations |
|---|---|---|
| (1, 1) | 24 / 24 | 24 / 24 |
| (4, 3) | 22 / 24 | 23 / 24 |

The three middle starts go to ALLD under (1,1) and to the ALLC–DISC edge under (4,3) in every replicate of both chains. Under (4,3), the disagreements are one replicate from (0.50, 0.25, 0.25) that fixed at ALLD (both chains) and one replicate from (0.40, 0.55, 0.05) that reached the edge (mean-field chain only); both starts are the ones closest to a basin boundary, and the same seeds give the same outcome in the two chains in all but one case, so these are demographic fluctuations in a population of 100, not an effect of simulating private reputations.

### Not yet done

- SC: no robust starting point goes to ALLD under both depth pairs (the ALLD basin of SC is small); choose_initial_points returns 6 points.
- SH: the deterministic trajectories from most grid points under (1,1) do not reach a vertex or the edge before the integrator's stopping criterion (classified "other"); this must be resolved before SH is run.
- SS: to be redone with this design (the first version, with the Fermi rule and an edge test that ignored the finite-N effects above, was removed).

## Supplementary simplex figure (`run_simplex.py`, `results/simplex/`)

Run order: `python run_simplex.py basins`, `starts`, then `run --norm .. --k1 .. --k2 ..` for each condition, then `figure`.

**Reputation layer.** As above (`ReputationModel`): at each composition, private records simulated from all-good, 100 burn-in and 300 sampled sweeps, strategy-mean expected payoffs per interaction, cached.

**Update rule.** Pairwise imitation with the Fermi rule, as in Kawakatsu et al. (PNAS 2024). Their code (github.com/tkessinger/NeutralGossip, `update_fitnesses!`, `copy_strategy!`) divides payoffs by N and uses selection strength 1. At N = 100 that strength leaves the paths dominated by drift (their own Fig. 2B–D trajectories are jagged), so we use selection strength 10 on per-interaction payoffs. No mutation.

**Stopping rule and edge continuation.** A run stops as soon as one strategy is extinct (or at fixation): without mutation the population is then confined to an edge. The outcome is taken after the remaining one-dimensional dynamics, continued with the deterministic replicator flow of the verified engine (`verified/engine/irsim.run`, time step 0.05) from the landing point (not drawn). Reason: selection along the ALLC–DISC edge (Π_DISC − Π_ALLC ≤ 3.6×10⁻³ under (1,1); 4×10⁻⁷ for SJ (4,3), 2×10⁻⁶ for SH (3,0), 6×10⁻⁵ for SC (2,0)) and along the low-reputation part of the ALLD–DISC edge (DISC earns only slightly less than ALLD; VERIFICATION_REPORT §4.1) is below what a population of 100 and the sampling noise of the simulated payoffs (~10⁻³) resolve; simulated to the end, runs there finish by drift (earlier version: fixation at ALLC under the selected pairs; one-step SH runs drifting to DISC along the ALLD–DISC edge).

**Outcome.** Cooperative if the continued state has realized cooperation ≥ 0.01 (the attractor-based definition of the verified analysis); compared with the replicator outcome from the same start (engine).

**Basins and equilibria.** Shading: the cooperative basin of Fig. 3, read from `../figure3/data/basins*` (run the Fig. 3 notebook first; same smooth boundary). Panel size and fonts as in Fig. 3. Markers: `equilibria.csv` of the verified Fig. 3 analysis, plus the points where the ALLD–DISC edge flow reverses at a jump of the all-good reputation branch (one-step SC, SH, SJ and SH (3,0); `results/validation/alld_disc_edge_reversals.csv`): these are not roots, so `equilibria.csv` omits them, but they bound the cooperative basin. Labels: intended cooperation at the stable cooperative state simulated with private reputations (N = 100, composition of that state rounded to counts; mean of 10 runs of 300 burn-in and 1,000 sampled sweeps; `results/validation/simulated_intended_cooperation.csv`). Simulated vs mean field: SC (1,1) 99.62% vs 99.63%, SH (1,1) 99.50% vs 99.53%, SJ (1,1) 99.51% vs 99.53%, SS (1,1) 99.62% vs 99.63%; SC (2,0), SH (3,0), SJ (4,3) >99.99% in both; SS (1,2) at (ALLC, DISC) = (20, 80) 99.52% vs 99.52%.

**Starting points** (`results/validation/initial_points_representative.json`, `choose_starts`): per norm, the same points under both depth pairs; the simplex is split into outcome classes (cooperative under both depth pairs, only under the selected pair, defective under both); each class with ≥ 3% of the area gets starts in proportion to its area (two for ≥ 10%), placed at the k-means centres of the class, at least 0.06 from a class boundary and 0.05 from the simplex edges (thin classes along an edge — one-step SH, the defective strip of SC — with ≥ 8% area are searched again with smaller margins).

**Agreement** (N = 100, 3 runs per start; outcome after the edge continuation versus the replicator outcome from the same start): SC (1,1) 30/30, SC (2,0) 30/30, SH (1,1) 27/27, SH (3,0) 27/27, SJ (1,1) 27/27, SJ (4,3) 27/27, SS (1,1) 24/24, SS (1,2) 24/24. Under SS (1,2) the cooperative runs reach the ALLC–DISC edge with ALLC present in all but one run and then flow to the stable edge mixture f_ALLC = 0.197.

**Manuscript Fig. 3 versus the corrected solver.** The manuscript Fig. 3 was drawn with the earlier notebook (`Fig3_simplex_dynamics.ipynb`), whose reputation solver iterates the stationary map synchronously for at most 1,000 steps; under SJ and SS it does not converge at many compositions (verified `previous_version/Simplex_Solver_Changes.md`: 914 of 3,074 grid points for SJ (4,3), 504 for SS (1,2), 457 for SS (1,1)). Its ALLD–DISC edge points for SS (1,1), SJ (4,3) and SS (1,2) (f_DISC = 0.365, 0.501, 0.362) are therefore misplaced; the corrected values are 0.239, 0.282 and 0.206. An independent check with the agent-based reputation layer (N = 100, 8 runs of 1,000 sampled sweeps; `results/validation/alld_disc_threshold_check.csv`) at points between the two values agrees in sign and size with the corrected solver, not with the earlier one: e.g. SJ (4,3) at f_DISC = 0.40, Π_DISC − Π_ALLD = +0.635 ± 0.001 (simulated), +0.643 (corrected solver with finite-N payoffs), −0.725 (earlier solver, not converged). The shaded Fig. 3 regenerated from the verified fields is in `../figure3/`.

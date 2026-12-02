# Supplementary Note 4.6: Invasion by temporally correlated mutants

This folder extends the invasion analysis of Supplementary Note 4 to rare mutants whose intended actions are correlated across their successive donation opportunities (two-state Markov chain; strict alternation, independent and persistent behaviour as special cases). It is separate from the verified packages in `../verified/`, which are not modified; the resident theory (reputation map, assessment probabilities, root selection) is copied verbatim from `verified/figure5_ed7/Figure5_Opportunistic_Invasion.ipynb` and reproduces its numbers (r_R = 0.9999996 and 0.986509, δ_c = 0.365299).

Start with **[ANSWER_AND_RECOMMENDATIONS.md](ANSWER_AND_RECOMMENDATIONS.md)** (the answer to Christian's question, the status of every claim and the recommendations for the main text), then the LaTeX draft.

## Contents

| Path | Contents |
|---|---|
| `latex/SN4_6_temporally_correlated_mutants.tex` | Complete draft of Supplementary Note 4.6, written with the macros, theorem environments and labels of `Manuscript_revised_2.tex`; insert after Supplementary Section 4.5. |
| `latex/main_text_and_scope_edits.tex` | Suggested replacement for the SI paragraph "Scope of the invasion analysis", two-sentence additions to Results and Discussion, one sentence for Methods, notation rows. |
| `latex/SN4_6_preview_in_manuscript.pdf` | Pages 38–50 of the manuscript compiled with the note inserted (stand-in document class; all cross-references resolve; statements S14–S27, Tables S7–S10, Supplementary Figs. S1–S4 in this compile; existing figures not shipped here appear as boxes). |
| `latex/tables/` | Table rows generated from the data by `code/make_tables.py` (embedded in the draft). |
| `figures/SN46_Fig_*.{pdf,svg}` | Four figures: sampling (washing out of temporal structure), landscapes, security across norms, individual-based validation. Captions are in the draft. |
| `code/tcm.py` | Theory: sampled behaviour, augmented chain (dense solve, block-matrix form, per-opportunity chain), closed-form Markov-input map, invasion payoff. |
| `code/security.py` | Security criterion inf H over a regime of feasible sampled correlations; largest invasion payoff. |
| `code/analysis.py` | All numerical analyses (writes `data/analysis/`). |
| `code/tcmsim.c`, `code/tcmsim.py` | Individual-based simulation (C, ctypes; compiled on first use) of the original event algorithm with Markov and O-DISC mutants, plus a reference observation mode. |
| `code/run_validation.py` | Validation sets V1–V7 and V3b (writes `data/simulation/`). |
| `code/make_figures.py`, `code/make_tables.py` | Figures, LaTeX table rows and `data/key_numbers.json`. |
| `validation/test_theory.py` | Nine consistency checks of the theory module (output in `validation/test_theory_output.json`). |
| `manifest.csv` | Relative paths, sizes and SHA-256 checksums. |

## Reproducing

Python ≥ 3.11 with NumPy, SciPy, pandas and Matplotlib (`requirements.txt`), and a C99 compiler. From `code/`:

```
python ../validation/test_theory.py   # ~2 s
python analysis.py                    # ~6 min (security scan dominates)
python run_validation.py              # ~6 min on 4 cores (V1–V7, V3b)
python make_figures.py
python make_tables.py
```

The saved data reproduce the figures and tables without rerunning the scans.

## Model conventions

* Resident: highest strictly stable root of a homogeneous DISC population (the Figure 5 / ED Fig. 8 convention), e1 = e2 = 0.02, β = 1, b/c = 5 unless stated; selected depths SC (2,0), SH (3,0), SJ (4,3), SS (1,2).
* Mutant: intends C/D by a stationary Markov chain over its own donation opportunities, with stationary cooperation χ and lag-one correlation λ (λ ≥ λ_min(χ) = −min(χ,1−χ)/max(χ,1−χ)); unconditional (does not use images).
* Observation: in the original event algorithm a given resident observes a given donation of the mutant with probability θ = 1/n_obs, independently; the observed actions have correlation λ_θ = θλ/[1 − (1 − θ)λ]. Complete observation (θ = 1) and Bernoulli observation at fixed θ are reference models, used separately and labelled as such.
* Reputation ρ(χ, λ_θ): stationary image probability of the chain (observed action, latent record). Invasion payoff Λ_X = r_R − χ + (b/c)(ρ − r_R), the normalization of Lemma S5.

## Simulations

The event algorithm is that of the verified Figure 2 engine (donor uniform, recipient uniform among the others, observer uniform among record keepers, only the observer's record of the donor is updated). Markov mutants keep no records and never observe (like ALLC/ALLD there); O-DISC mutants keep records and observe. Reputations are exact time averages over population events of the resident observers' image probabilities; run lengths are given in record updates per resident–mutant pair. Predictions are evaluated with the empirical assessment probabilities (to separate temporal effects from finite-population changes of the resident environment caused by the few mutants present) and with the mean-field values.

| Set | Purpose |
|---|---|
| V1 | Original model, alternator vs independent χ = 1/2 vs O-DISC δ = 1/2, SJ (4,3), α ∈ {1, 0.8}, 25–200 residents, 4 replicates × 4·10⁸ events |
| V2 | Original model, persistence scaled with the number of observers (λ̃ ≈ 0.19, 0.50, 0.80), χ ∈ {0.5, 0.9} |
| V3, V3b | Highly persistent mutant (λ̃ = 0.95): finite-time estimates, initial-state bias, autocorrelation, dependence on mutant number and population size |
| V4 | Reference model, θ from 0.02 to 1: alternator, independent and persistent mutants |
| V5 | SC (2,0), α = 1: alternator under complete observation (invades) and in the original model (excluded) |
| V6 | Recovery of the independent-mutant theory (χ ∈ {0.2, 0.8, 0.95}, O-DISC δ = 0.1) |
| V7 | SS (1,2), α = 0: persistent vs independent mutant near the resident |

Summary (`data/simulation/validation_summary.csv`): 94 mutant groups; |simulated − predicted reputation| ≤ 0.0066 (median 0.0004); 95% within 2 SE, 98% within 3 SE; realized-donation payoffs within 0.034 (median 0.002) of the predictions.

## Scope

Rare-mutant invasion at the selected resident root under the closure assumptions (A1)–(A2) for the resident environment. Proven statements cover unconditional Markov (and finite-state) behaviour; statements about the persistent class at intermediate correlations and about complete observation rest on grid calculations. Mutants that condition on their own reputation, on recipients' identities or histories, or on who observes are not covered (except by the error-free bound). These results do not establish evolutionary stability against arbitrary mutants.

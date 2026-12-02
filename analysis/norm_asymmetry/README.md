# Norm-dependent direction of asymmetric reputational inertia

This analysis answers why different social norms favour different directions of asymmetric reputation updating, and in particular why only Simple Standing benefits from a longer recovery than warning path ($k_2>k_1$). It relates the result to the diagnostic value of assessments and to the empirical literature on asymmetric impression updating.

## Start here

| Document | Content |
|---|---|
| [docs/Report_norm_dependent_asymmetry.md](docs/Report_norm_dependent_asymmetry.md) | Research report: summary, theory, numerical results, interpretation, limitations, figure captions |
| [docs/SI_Section_3_5_diagnostic_value.tex](docs/SI_Section_3_5_diagnostic_value.tex) | Proposed Supplementary Section 3.5 (LaTeX, manuscript macros), with propositions, proofs, tables and figure environments; `docs/SI_Section_3_5_preview.pdf` is a standalone compilation (references to the rest of the manuscript show as ??) |
| [docs/Suggested_revisions_Results_Discussion.md](docs/Suggested_revisions_Results_Discussion.md) | Current text versus proposed LaTeX replacements for the Results, Discussion, Introduction, Abstract and SI |
| [docs/Reply_to_Christian.md](docs/Reply_to_Christian.md) | Concise explanation for the reply to Christian Hilbe (long and short versions) |
| [figures/](figures/) | Figures R1–R5 (PDF, SVG, PNG) |

## Model and conventions

The model is that of the manuscript and of `verified/Model.md`: direct-reset inertial records, private assessment, mean-field closure with conditionally independent images, $b/c=5$, $e_1=e_2=0.02$ and $\alpha=\beta=1$. Second-order norms are extended continuously, $\nu(C,B)=p$ and $\nu(D,B)=q$ with $p,q\in[0,1]$. All population-level computations (stationary reputations relaxed from all-good, replicator dynamics, mean cooperation over the 512 shifted-Halton initial compositions) use the verified C engine `verified/engine/irsim.c` unchanged. It accepts arbitrary assessment probabilities, and the four norms reproduce the published Fig. 4 values to about $10^{-9}$ and Supplementary Table S-thresholds exactly.

## Code (`code/`)

| File | Purpose |
|---|---|
| `nalib.py` | Core library: continuous norms, reputation map and complex-step derivative, exact log-odds identity, engine wrappers, resident roots and invasion quantities, exact decomposition of misleading assessments by cause, likelihood-ratio diagnosticity |
| `a1_diagnosticity.py` | Assessment patterns and diagnostic value in identical environments, along a base-rate family and in self-consistent stationary states |
| `a2_direct_feedback.py` | Direct, feedback and total effects of adding one warning or recovery state; depth sweeps; linear-response matrices |
| `a3_objectives.py` | Optimal allocations of the four norms under several objectives (diagnosticity only, separation, finite-population separation, fold-free separation, cooperation, basin, edge threshold) |
| `scans.py` | Resumable parallel scans with the verified engine: `interp` (SJ→SS, 21 values of $p$ × 45 allocations), `pq` (6×6 grid × $K\in\{0,3,5\}$); `interp_q0` (SH→SC control) is defined but was not run |
| `a4_pq_meanfield.py` | Mean-field statics over a 21×21 $(p,q)$ grid × 45 allocations |
| `a5_interp_summary.py` | Optimal allocations and switch points along the SJ→SS family |
| `ibs.py` | Individual-based simulation (event algorithm copied from `verified/figure2_ed1/Figure2.ipynb`) along the SJ→SS family |
| `figstyle.py`, `fig_*.py` | Figures R1–R5 |

## Data (`data/`)

| File | Content |
|---|---|
| `a1_*.csv` | Assessment probabilities, causes of misleading assessments, likelihood ratios |
| `a2_increments.csv`, `a2_sweeps.csv`, `a2_attribution_selected.csv`, `a2_linear_response.csv` | Direct versus feedback decomposition |
| `a3_objectives_4norms.csv`, `a3_best_allocations_*.csv` | Objectives and optimal allocations of the four norms |
| `scan_interp.csv`, `scan_interp_final_rho.npz` | SJ→SS scan: statics, local protection, edge threshold, evolution (final realized cooperation per initial composition) |
| `a5_interp_best.csv`, `a5_interp_switch.csv` | Optimal allocations and switch points along SJ→SS |
| `a4_pq_meanfield.csv`, `a4_pq_summary.csv`, `a4_pq_shares.csv` | Norm plane, mean-field statics |
| `scan_pq.csv`, `scan_pq_final_rho.npz`, `scan_pq_shares.csv` | Norm plane, evolution at $K\in\{0,3,5\}$ |
| `ibs_interp.csv`, `ibs_vs_meanfield.csv` | Finite-population check along SJ→SS |

## Reproduction

```bash
cd analysis/norm_asymmetry/code
```

```bash
python3 a1_diagnosticity.py && python3 a2_direct_feedback.py && python3 a3_objectives.py
```

```bash
python3 scans.py interp 4 && python3 scans.py pq 4
```

```bash
python3 a4_pq_meanfield.py && python3 a5_interp_summary.py && python3 ibs.py 4 5
```

```bash
for f in fig_diagnosticity fig_objectives fig_feedback fig_interpolation fig_pq_plane; do python3 $f.py; done
```

The scans are resumable and take about 2.5 h on four cores in total; everything else takes minutes. Python ≥ 3.11 with numpy, scipy, pandas, matplotlib and numba, and a C99 compiler for the engine.

## Colour conventions

Figures follow the manuscript's Fig. 1 semantics where possible: orange for tolerance and warning, teal for strictness and recovery (orange–green fails colour-vision-deficiency checks, orange–teal passes), blue for positive and pink for negative assessments. All categorical palettes were checked with a colour-vision-deficiency validator. Panels comparing four norms are faceted rather than overlaid, because no four hues pass all pairwise checks.

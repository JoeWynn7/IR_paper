# Revision of 2026-12-08

Working folder for the NHB submission revision.

## manuscript/
- `Manuscript_revised_4.tex` — revised manuscript (main text, Extended Data, SI), from `Manuscript_revised (3).tex`.
- `new_bib_entries.bib` — entries to add: `murase2023stochastic` (main bib) and `SI-ohtsuki2015` (SI bib).
- `removed_generous_material.tex` — text removed in this revision (generous-discriminator analysis, former SI Section 4.5 and Table S6), kept for restoring if a reviewer asks.
- `changes.diff` — line-by-line diff against revision 3.
- `references_updated.bib`, `references_SI.bib` — bibliographies (with the two entries above already added).
- `figures/` — figure files (copied from `manuscript/` on 2026-12-08, plus `finite_infinite_validation.pdf`).
- `wlscirep.cls`, `naturemag-doi.bst`, `jabbrv*` — template files, so the folder compiles on its own.

Compile: `pdflatex`, `bibtex Manuscript_revised_4`, `bibtex SI` (multibib), `pdflatex` twice. The SI bibliography uses `naturemag.bst` and `multibib.sty` from the TeX distribution.

Changes in revision 4: removed the generous-discriminator material; cited Murase & Hilbe 2023 in the main text; unified timescale-separation citations; unified terminology ("depth pair", "symmetric one-step inertia"); "Supplementary Section" -> "Supplementary Note"; replaced hard-coded figure/equation numbers in the SI with \ref/\eqref; fixed a typo in SI 1.1.

Still to do outside the .tex: relabel in-figure legends (Fig. 2, Fig. 5, ED Figs 6 and 8) to the new terminology; change the SC label in Fig. 3c to ">99.99%".

## abm_simulation/
Agent-based evolutionary simulation (in progress).

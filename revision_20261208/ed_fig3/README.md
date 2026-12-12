# Extended Data Fig. 3: highest stable reputation of homogeneous DISC populations

Self-contained folder. Open `Extended_Data_Figure3.ipynb` here and `Run All` (a few seconds with the saved tables;
`RECOMPUTE = True` regenerates both planes from the equations in the notebook, about an hour).
Dependencies: NumPy, pandas, SciPy, Matplotlib.

- a-d: one-step inertia (1,1), tolerance strength α vs strictness strength β (161 x 161).
- e-h: α = β = 1, tolerance depth k1 vs strictness depth k2 (0-8).
- Colour: highest stable r* of a homogeneous DISC population; hatching: two stable equilibria (bistable).

Change from the previous version (visual only): bistable hatching in white with 0.8-pt lines, region outline as a
white line with a dark edge, thinner grey grid in e-h, legend patches matching the panels. Data and equations are
copied unchanged from `verified/figure3_ed2-ed5_ed9` (Extended_Data_Figure2.ipynb; there labelled ED9).

Bistable cells (k1, k2 plane, of 81): SC 60, SH 60, SJ 30, SS 3; none of the selected multi-step pairs is bistable.

Outputs in `figures/`: combined figure, 8 single panels (no titles, labels or tick numbers), legend, colorbar
(PDF, SVG, PNG).

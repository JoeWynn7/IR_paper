# Suggested revisions to the Results, Discussion and Supplementary Information

These revisions are supported by the analysis in `Report_norm_dependent_asymmetry.md`. Each item gives the current text of `Manuscript_revised_2.tex` (line numbers refer to that file) and a proposed replacement in LaTeX. The changes are deliberately local: the main text keeps its current structure and figures, and the new theory goes into a new Supplementary Section 3.5 (`SI_Section_3_5_diagnostic_value.tex`) with four or five new Supplementary Figures (R1–R5 of `analysis/norm_asymmetry/figures`).

New labels used below: `si:diagnostic` (new Supplementary Section 3.5), `tab:si-switch`, and figure labels `fig:si-diagnosticity`, `fig:si-objectives`, `fig:si-feedback`, `fig:si-interpolation`, `fig:si-pq`. New reference: `vaish2008` (bib entry at the end).

---

## R1. Results, Fig. 2 section, interpretation of the depth landscape (line 160)

**Current (last sentence):**

> The appropriate asymmetry of inertia therefore depends on which assessments are more likely to undermine the association between cooperation and good reputation.

**Proposed replacement for that sentence:**

```latex
The appropriate asymmetry of inertia therefore depends on which assessments are more likely to undermine the association between cooperation and good reputation, that is, on how diagnostic positive and negative assessments are of an individual's strategy. Under SC and SH, unconditional defectors receive positive assessments only through errors, whereas discriminators are condemned for justified refusals, so that positive assessments are far more informative than negative ones. Under SS the reverse holds. Discriminators and unconditional cooperators are condemned only through errors and disagreement, whereas unconditional defectors are approved whenever they refuse a recipient in bad standing (Supplementary Section~\ref{si:diagnostic} and Supplementary Fig.~\ref{fig:si-diagnosticity}).
```

---

## R2. Results, "Cooperation depends on how inertia is allocated", mechanism paragraph (line 214)

**Current:**

> The asymmetry favoured under SS reflects a distinctive feature of its assessment rule. Unlike SC and SH, SS allows unconditional defectors to receive positive assessments for refusing to cooperate with bad recipients. Unlike SJ, however, SS approves all acts of cooperation, irrespective of the observer's view of the recipient. Consequently, positive assessments under SS do not necessarily indicate cooperative behaviour, whereas negative assessments are less likely to result from cooperation itself. A longer recovery path makes it more difficult for defectors to establish good reputations without substantially compromising the ability of cooperative individuals to recover theirs. Under SJ, the same positive assessments of defectors are accompanied by negative assessments of cooperative individuals, arising from differences in how donors and observers regard recipients. Inertia along both paths is therefore beneficial, with greater protection of good standing. These results suggest that the relative benefits of tolerance and strictness depend on how informative positive and negative assessments are about an individual's strategy.

**Proposed replacement:**

```latex
Two properties of a norm determine which allocation is favoured. The first is the diagnostic value of assessments, that is, how strongly a positive or a negative assessment indicates a cooperative rather than a defective strategy. For a given stream of assessments, the misjudgement of each strategy decreases geometrically with the length of the path that guards it, at a rate set by how often that strategy receives misleading assessments. Inertia is therefore most effective when it is placed against the less diagnostic kind of assessment, so that losing and regaining good standing require comparable amounts of evidence (Supplementary Section~\ref{si:diagnostic}). Under SS, unconditional defectors are approved for refusing recipients in bad standing, whereas cooperative individuals are condemned only through errors and disagreement. Negative assessments are thus far more diagnostic than positive ones, and a longer recovery path excludes defectors at little cost to cooperators. The second property is how reputations feed back on subsequent assessments. Under SJ, as under SS, defectors are approved for refusing recipients in bad standing, but helping such recipients is condemned. A loss of standing among recipients then increases the negative assessments of cooperative individuals, so that strictness can trigger a self-reinforcing loss of good standing and even invert reputations. Tolerance prevents this and, by keeping recipients in good standing, also removes the occasions on which defectors are approved. Feedback of this kind shifts the favoured allocation towards tolerance. It is strong under SJ, SH and SC but absent under SS, where all help is approved. Interpolating between SJ and SS by increasing the probability that helping a recipient in bad standing is approved shifts the most cooperative allocation gradually from tolerance-dominated to strictness-dominated, with the transition at intermediate values (Supplementary Fig.~\ref{fig:si-interpolation}). Across all second-order norms, strictness-dominated updating is favoured only near SS (Supplementary Fig.~\ref{fig:si-pq}).
```

*Optional shorter version, if space is tight:*

```latex
These differences reflect two properties of a norm. First, inertia is most effective when placed against the less diagnostic kind of assessment. Under SS, unconditional defectors are approved for refusing recipients in bad standing, whereas cooperative individuals are condemned only through errors and disagreement, so that positive assessments are far less informative than negative ones. Under SC and SH, the reverse holds. Second, reputations feed back on assessments. Under SJ, which shares SS's approval of refusals but condemns help to recipients in bad standing, a loss of standing among recipients increases the negative assessments of cooperative individuals, so that strictness can trigger a self-reinforcing loss of good standing. This feedback, which is absent under SS, shifts the favoured allocation towards tolerance (Supplementary Section~\ref{si:diagnostic}).
```

---

## R3. Results, end of the first paragraph of the same section (line 212)

**Current (last sentence):**

> The four depth pairs identified solely from reputation statistics also maximize mean cooperation at their respective total depths.

**Proposed addition after it:**

```latex
At larger total depths under SC, SH and SJ, the allocation that maximizes reputational separation can contain one recovery state more than the one that maximizes cooperation. This additional state creates a low-reputation trap in populations rich in discriminators. Among allocations without such a trap, the two criteria select the same allocation (Supplementary Fig.~\ref{fig:si-objectives}).
```

---

## R4. Discussion, paragraph on the allocation of inertia across norms (line 294)

**Current (sentence in the middle):**

> Moreover, the allocation of inertia that favours cooperation differs across norms, reflecting differences in how cooperative individuals receive negative assessments and how defectors receive positive ones.

**Proposed replacement:**

```latex
Moreover, the allocation of inertia that favours cooperation differs across norms. It reflects both the diagnostic value of positive and negative assessments under each norm and the feedback through which the resulting reputations change subsequent assessments. This feedback always favours tolerance in our model, because a loss of standing among recipients can increase the negative assessments of cooperative individuals.
```

---

## R5. Discussion, paragraph on impression updating (line 298)

**Current:**

> The asymmetry of reputation updating also has implications for understanding how individuals revise their impressions of others. Empirical research suggests that negative moral information can have greater diagnostic value than positive information~\cite{skowronski1989,mendesiedlecki2013diagnostic}, whereas other evidence indicates that unfavourable moral impressions can be more uncertain and subject to revision than favourable ones~\cite{siegel2018}. Our model suggests that the benefits of asymmetric updating may depend on the social norms through which individuals interpret behaviour. Importantly, the updating rules that favour cooperation in our model need not coincide with those adopted by individuals in natural settings. Whether individuals adjust the evidence required to revise favourable and unfavourable impressions according to the prevailing social norm remains an open empirical question. Our framework also suggests a distinction between overturning an established impression and modifying one's behaviour towards an individual before that impression is overturned. This distinction could be examined experimentally by measuring how social evaluations and cooperative decisions change as inconsistent behavioural information accumulates.

**Proposed replacement:**

```latex
The asymmetry of reputation updating also relates to how people revise their impressions of others. People often weight negative social information more heavily than positive information, a bias that emerges early in development~\cite{vaish2008}. In moral judgement, this negativity bias has been attributed to diagnostic value: immoral individuals sometimes behave morally, whereas moral individuals rarely behave immorally, so negative behaviour is more informative. In the ability domain the asymmetry is reversed~\cite{reeder1979,skowronski1989,mendesiedlecki2013diagnostic}. Our results show a related dependence on diagnostic value. Simple Standing, the only norm under which a good reputation is best made easier to lose than to regain, has the structure of the morality domain: defectors are often approved, whereas cooperators are rarely condemned. Scoring and Shunning have the structure of the ability domain: defectors cannot earn approval except by error. Under these norms, as under Stern Judging, protecting good standing while allowing bad standing to be revised favours cooperation. This resembles the finding that unfavourable moral impressions are more uncertain and more readily revised than favourable ones~\cite{siegel2018}. In our model, however, the diagnostic value of an assessment is not a fixed property of behaviour. It depends on the social norm, on errors and on the reputations held in the population, and the reputations formed in turn change how subsequent actions are assessed. Under Stern Judging, this feedback overrides the diagnostic value of individual assessments. The updating rules that favour cooperation in our model need not coincide with those adopted by individuals in natural settings, and whether individuals adjust the evidence required to revise favourable and unfavourable impressions according to the prevailing social norm remains an open empirical question. Our results predict, for example, that endorsing the refusal of help to individuals of bad reputation should make positive behaviour less diagnostic and slow the restoration of favourable impressions. Our framework also suggests a distinction between overturning an established impression and modifying one's behaviour towards an individual before that impression is overturned. This distinction could be examined experimentally by measuring how social evaluations and cooperative decisions change as inconsistent behavioural information accumulates.
```

---

## R6. Introduction, sentence on impression updating (line 114), optional

**Current:**

> Studies of impression updating have shown that the influence of positive and negative behavioural information depends on its diagnostic value and on observers' existing beliefs~\cite{reeder1979,skowronski1989,mendesiedlecki2013diagnostic,siegel2018}.

**Proposed:**

```latex
Studies of impression updating have shown that negative information often weighs more than positive information~\cite{vaish2008}, and that the influence of positive and negative behavioural information depends on its diagnostic value and on observers' existing beliefs~\cite{reeder1979,skowronski1989,mendesiedlecki2013diagnostic,siegel2018}.
```

---

## R7. Supplementary Section 3.4, last sentences of the first paragraph (line 1182)

**Current:**

> The simulation-based selection in Fig.~2 mirrors this pattern; these examples explain the direction of the observed asymmetries but do not by themselves derive optimal depths.

**Proposed:**

```latex
The simulation-based selection in Fig.~2 mirrors this pattern. Supplementary Section~\ref{si:diagnostic} quantifies the diagnostic value of the resulting assessments, derives how the depths act on it and identifies the feedback that modifies the resulting allocation.
```

**Also in Section 3.4 (line 1195), current:**

> The model does not imply that one particular direction of asymmetry is universally optimal.

**Proposed:**

```latex
The model does not imply that one particular direction of asymmetry is universally optimal (Supplementary Section~\ref{si:diagnostic}).
```

---

## R8. Supplementary Information overview (line 541) and Table of contents

Add after "...analyzes reputation stability and norm-dependent reputation formation,":

```latex
quantifies the diagnostic value of assessments and its relation to the direction of asymmetric inertia,
```

---

## R9. Abstract (optional, one clause)

**Current:**

> We show that different norms benefit from distinct asymmetries that counteract their characteristic forms of reputational distortion, improving discrimination between cooperators and defectors and agreement among observers.

**Proposed:**

```latex
We show that different norms benefit from distinct asymmetries that counteract their characteristic forms of reputational distortion, depending on how informative positive and negative assessments are and on how reputations feed back on subsequent assessments, improving discrimination between cooperators and defectors and agreement among observers.
```

(This lengthens the abstract by about 20 words. Keep the current abstract if the word limit is binding.)

---

## New bibliography entry

```bibtex
@article{vaish2008,
  author  = {Vaish, Amrisha and Grossmann, Tobias and Woodward, Amanda},
  title   = {Not all emotions are created equal: the negativity bias in social-emotional development},
  journal = {Psychol. Bull.},
  volume  = {134},
  pages   = {383--403},
  year    = {2008},
  doi     = {10.1037/0033-2909.134.3.383}
}
```

## Notes for the authors

- **Placement.** The new Supplementary Section 3.5 should follow Section 3.4 (`si:distortion`). The present Section 3.5 (`si:evolution`, "Evolutionary outcomes and cooperative basins") becomes 3.6, and its labels are unchanged.
- **Figure numbering.** The new Supplementary Figures become S2–S6 (the current S1 is the cross-scale comparison). If space is limited, R1, R3 and R4 carry the essential content; R2 and R5 can be merged into the text or omitted.
- **Verified package.** None of the main or Extended Data figures changes. The new analysis uses the verified engine without modification and reproduces Fig. 4 and Supplementary Table S-thresholds.

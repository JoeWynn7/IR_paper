# The norm-dependent direction of asymmetric reputational inertia

**Diagnostic value of assessments, reputation feedback, and why Simple Standing is different**

Research report prepared in response to Christian Hilbe's question. All numbers refer to the reference parameters of the manuscript ($b/c=5$, $e_1=e_2=0.02$, $\alpha=\beta=1$) unless stated otherwise. Code and data are in `analysis/norm_asymmetry/`. The proposed Supplementary Section is `docs/SI_Section_3_5_diagnostic_value.tex`, the suggested text revisions are in `docs/Suggested_revisions_Results_Discussion.md`, and a short reply for Christian is in `docs/Reply_to_Christian.md`.

---

## Summary

**The question.** Empirically, people often weight negative moral information more heavily than positive information, so that a good reputation is easier to lose than to gain. In our model this corresponds to $k_2>k_1$. Only Simple Standing (SS) benefits from this direction. Scoring (SC) and Shunning (SH) favour tolerance-dominated updating ($k_1>k_2$), and Stern Judging (SJ) favours inertia on both paths, with slightly more on the warning path. Why?

**Short answer.** The direction of asymmetry that helps cooperation is set by two things.

1. **Diagnostic value: which assessments carry information about strategies under the norm (direct effect).** The norms differ only in how they judge actions towards recipients in bad standing, and these judgements decide which assessments are misleading:
   - Under SC and SH, defectors obtain positive assessments only by error, whereas cooperators are condemned for justified refusals (SC, SH) or for helping recipients in bad standing (SH). Positive assessments are highly diagnostic and negative ones are not.
   - Under SS the pattern is reversed. Cooperators are condemned only by error or disagreement, whereas ALLD is approved every time it refuses a recipient in bad standing. Negative assessments are diagnostic and positive ones are cheap for defectors.

   This is the same structure that the diagnosticity account of the moral negativity bias assumes: immoral people sometimes behave well, but moral people rarely behave badly. For a fixed stream of assessments, inertia should be placed against the less diagnostic kind of assessment. A Bayesian-like "evidence balance", $(k_1+1)\,D^-\approx(k_2+1)\,D^+$, where $D^\pm$ is the log-likelihood ratio of one positive or negative assessment, captures this. With assessment probabilities held fixed, the sign of $D^+-D^-$ predicts the direction of the separation-optimal allocation for 98.6% of all 441 second-order norms on a $21\times21$ grid.

2. **Feedback: how the reputations produced by inertia change subsequent assessments (indirect effect).** Under norms that condemn help to recipients in bad standing (SH, SJ), and under norms that condemn justified refusals (SC, SH), a loss of standing by recipients increases the negative assessments of cooperators. Loss of standing is therefore self-reinforcing, and it can produce all-bad (SC, SH), uninformative (SJ) or inverted (SJ) reputation equilibria. Strictness feeds such traps, whereas tolerance escapes them and, under SJ, also excludes defectors indirectly by removing recipients in bad standing whom ALLD could be approved for refusing.
   - Across the whole norm plane, feedback never moves the optimal allocation towards strictness. It reverses the direction suggested by diagnosticity alone, towards tolerance, for 35% of norms, including SJ.
   - SS is the norm at which this feedback is weakest. It approves all help ($p=1$), so cooperators' assessments are insensitive to the reputational environment, and the worst environment still gives discriminators positive assessments with probability 0.735, compared with 0.5 under SJ and 0.02 under SC and SH.

**Why SS is different.** SS is the only one of the four norms that combines uninformative positive assessments ($q=1$: refusals of recipients in bad standing are approved) with informative negative assessments and no self-reinforcing loss of standing ($p=1$: all help is approved). SJ shares the first property but not the second. Interpolating $p$ from 0 (SJ) to 1 (SS) at $q=1$ moves the optimal allocation monotonically from tolerance-leaning to strictness-leaning. The crossover lies at $p\approx0.55$ for separation and $p\approx0.65$ for mean cooperation, whereas diagnosticity alone would place every norm of this family on the strictness side. Over the full $(p,q)$ plane, a strictness-dominated optimum survives only in a neighbourhood of SS ($p\geq0.55$, $q\geq0.65$).

**Relation to the empirical literature.** The results support a connection between diagnostic value and the favourable direction of asymmetry: the classic moral negativity bias is favourable in an SS-like world. The connection has three limits:
- diagnosticity in the model is endogenous (set by the norm and by the reputational environment);
- feedback can override it (SJ is a counterexample to a purely diagnosticity-based prediction);
- different objectives (discrimination, cooperation, local stability) weight these effects differently.

The tolerance-dominated asymmetry favoured by SC, SH and SJ resembles the finding of Siegel et al. (2018) that good impressions are stable while bad impressions are volatile, which the authors interpret as adaptive where people sometimes make mistakes. These are qualitative correspondences between normative model results and descriptive findings, not tests of human updating.

---

## 1. Question, approach and definitions

In the model, losing good standing requires $k_1+1$ consecutive negative assessments and regaining it $k_2+1$ consecutive positive ones. "Easier to get a bad reputation than a good one" therefore means $k_1<k_2$, a strictness-dominated allocation. Figs. 2 and 4 and Extended Data Figs. 1 and 7 show that this allocation is favoured only under SS.

We distinguish four objectives and keep the manuscript's definitions throughout.

| Objective | Definition | Source in manuscript |
|---|---|---|
| Reputational discrimination | separation $\Delta r=\tfrac12(r_{\rm ALLC}+r_{\rm DISC})-r_{\rm ALLD}$ at equal strategy frequencies (mean field; simulations: $\Delta g$) | Fig. 2, ED Fig. 1, Eq. S-theory-separation |
| Cooperation | mean long-run realized cooperation $\bar\rho$ over 512 shifted-Halton initial compositions | Fig. 4, ED Fig. 7 |
| Cooperative basin | fraction $\omega_C$ of these compositions that reach a cooperative attractor | SI Table S-basins |
| Evolutionary (local) stability | pure DISC strictly resists rare ALLC and ALLD, $R_L<b/c<R_U$ | Eq. (1), ED Fig. 7 dots |

We add one diagnostic quantity: the **ALLD–DISC edge threshold** $f^*_{\rm DISC}$, the DISC frequency above which DISC out-earns ALLD on the all-good-selected branch (ED Fig. 8), and whether that branch ends at a **fold**.

**Direct and indirect effects.** For an architecture change at fixed composition we separate:
- the **direct effect**, the new reputation map applied to the stationary assessment probabilities of the old architecture, $\mathscr R_{\rm new}(u^*_{\rm old})-r^*_{\rm old}$;
- the **feedback**, $r^*_{\rm new}-\mathscr R_{\rm new}(u^*_{\rm old})$, which arises because population reputations, and hence subsequent assessments, change.

**Continuous norms.** We extend the norm parameters to $p,q\in[0,1]$ (the probabilities that help to, or refusal of, a recipient regarded as bad is approved). The verified engine accepts these directly. The interpolation SJ → SS is $q=1$, $0\le p\le1$.

**Two kinds of statement.** We distinguish empirical descriptions of human impression updating from the updating rules that favour discrimination or cooperation in the model. The model makes statements of the second kind only.

---

## 2. Norm-specific assessment patterns and their diagnostic value

### 2.1 Measures

For a cooperative strategy $I\in\{\rm ALLC,DISC\}$ we use the likelihood ratios

$$\mathrm{LR}^+_I=\frac{u_I}{u_{\rm ALLD}},\qquad \mathrm{LR}^-_I=\frac{1-u_{\rm ALLD}}{1-u_I},\qquad D^\pm=\ln \mathrm{LR}^\pm ,$$

pooled over ALLC and DISC with equal weights, as in $\Delta r$. These are the standard diagnosticity measures of the impression-formation literature. $D^+$ is the evidence that one positive assessment provides for "cooperative strategy rather than ALLD", and $D^-$ is the evidence that one negative assessment provides for the reverse.

When both misleading probabilities are below ½, positive assessments are more diagnostic ($\mathrm{LR}^+>\mathrm{LR}^-$) if and only if cooperators receive misleading assessments more often than defectors do ($E^-_{\rm coop}>E^+_{\rm def}$, the quantities of SI Eq. S-distortion; Lemma in the proposed SI section).

### 2.2 Identical reputation environment

The table below uses a perfectly discriminating environment with equal strategy frequencies: cooperators good, ALLD bad, so 1/3 of recipients are bad and observers agree. Each entry is the probability of a misleading assessment, with the norm-consistent part (the norm applied correctly to the intended action) and the part caused by errors.

| Norm | $P(-\mid$ALLC$)$ | $P(-\mid$DISC$)$ | $P(+\mid$ALLD$)$ | $D^+$ | $D^-$ |
|---|---|---|---|---|---|
| SC | 0.039 (norm 0, errors 0.039) | **0.353** (justified refusal condemned 0.327) | 0.020 (errors) | **3.69** | 1.61 |
| SH | **0.353** (help to bad condemned 0.320) | **0.353** (0.327) | 0.020 (errors) | **3.48** | 1.02 |
| SJ | **0.346** (help to bad condemned 0.320) | 0.033 (errors) | **0.340** (refusal of bad approved 0.327) | 0.87 | **1.25** |
| SS | 0.033 (errors) | 0.033 (errors) | **0.340** (refusal of bad approved 0.327) | 1.05 | **3.00** |

Three points stand out (Fig. R1a):
- The large differences between norms come almost entirely from **norm-consistent assessments that undermine discrimination**, not from errors. Errors contribute 0.013–0.039 under every norm.
- Under SC and SH the misleading assessments are negative assessments of cooperators. Under SS they are positive assessments of ALLD. Under SJ both occur, and **ALLC is the mirror image of ALLD**: ALLC is assessed positively exactly when the observer regards the recipient as good, ALLD exactly when the observer regards it as bad.
- **In this environment DISC is assessed identically under SJ and SS.** The two norms differ only in how help to a recipient regarded as bad is judged, which in a perfectly discriminating, agreeing population affects only ALLC. They also differ for DISC as soon as there is disagreement: under SJ, DISC is condemned at both kinds of disagreement ($2h_{GB}$), and under SS at only one ($h_{GB}$).

The error-free expressions (proposed SI Table) make the structure explicit. With $\bar b$ the probability that the observer regards a random recipient as bad, misleading assessments occur with probabilities $(1-p)\bar b$ (ALLC), $(2-p)h_{GB}+(1-q)h_{BB}$ (DISC) and $q\bar b$ (ALLD).

### 2.3 Base-rate dependence: norms differ only when bad standing is common

With errors, the identities

$$1-u_{\rm ALLC}=(1-\varepsilon)+\Phi_C'\,\bar b,\qquad u_{\rm ALLD}=e_2+|\Phi_D'|\,\bar b,\qquad \Phi_C'=(1-2e_2)[(1-e_1)(1-p)-e_1q],\ \ |\Phi_D'|=(1-2e_2)q$$

show that the diagnostic value of negative and positive assessments degrades with the prevalence of bad standing at norm-specific rates, $1-p$ and $q$ respectively. As $\bar b\to0$ all four norms give the same likelihood ratios, $\mathrm{LR}^+=\varepsilon/e_2=48$ and $\mathrm{LR}^-=(1-e_2)/(1-\varepsilon)=25$. Positive assessments are then more diagnostic than negative ones under every norm, because implementation errors add negative assessments of cooperators: $D^+>D^-$ if and only if $e_1(1-2e_2)>0$.

Fig. R1b shows $D^\pm$ against the frequency of ALLD in a discriminating population:
- **SC and SH:** $D^+$ stays high while $D^-$ collapses.
- **SS:** $D^-$ stays high while $D^+$ collapses.
- **SJ:** both decline together.

The norm-specific asymmetry of diagnostic value is therefore a property of populations with many defectors. Those are the compositions that decide whether cooperation can emerge, and so the cooperative basins. Near the pure-DISC vertex the norms are indistinguishable, which is consistent with the norm-independent pattern of local protection in ED Fig. 7.

### 2.4 Self-consistent stationary states: diagnosticity is endogenous

At equal frequencies, the actual stationary assessment probabilities (Fig. R1c; `data/a1_stationary_equal.csv`) depend strongly on the architecture.

| Norm, $(k_1,k_2)$ | $(r_{\rm ALLC},r_{\rm ALLD},r_{\rm DISC})$ | misleading: ALLC−, DISC−, ALLD+ | $D^+$ | $D^-$ |
|---|---|---|---|---|
| SC (0,0) | (0.961, 0.020, 0.477) | 0.039, 0.523, 0.020 | 3.58 | 1.25 |
| SC (2,0) | (1.000, 0.059, 0.958) | 0.039, 0.348, 0.020 | 3.70 | 1.62 |
| SH (0,0) | (0.048, 0.020, 0.021) | 0.952, 0.979, 0.020 | 0.54 | 0.01 |
| SH (3,0) | (0.987, 0.078, 0.981) | 0.339, 0.371, 0.020 | 3.47 | 1.02 |
| SJ (0,0), (1,1) | (0.5, 0.5, 0.5) | 0.50, 0.50, 0.50 | 0 | 0 |
| SJ (0,2) | (0.019, 0.410, 0.311) | inverted | −0.45 | −0.71 |
| SJ (4,3) | (0.974, 0.107, 1.000) | 0.322, 0.109, 0.314 | 0.92 | 1.16 |
| SS (0,0) | (0.966, 0.302, 0.850) | 0.034, 0.150, 0.302 | 1.10 | 2.03 |
| SS (1,2) | (0.997, 0.077, 0.989) | 0.033, 0.060, 0.320 | 1.09 | 2.68 |

The allocation of inertia changes the diagnostic value of the assessments it receives:
- Under SH, the all-bad state destroys all information ($D^\pm\approx0$): everyone is condemned for every action.
- Under SJ, the symmetric state carries no information, and strictness-dominated architectures produce inverted states in which positive assessments favour ALLD ($D^\pm<0$).
- Under SS, tolerance-heavy allocations raise ALLD's reputation, which lowers the fraction of bad recipients and thereby reduces ALLD's approvals. This raises $D^+$ (Fig. R1c, upper SS points).

This endogeneity is the bridge to the feedback analysis of Section 4.

---

## 3. How inertia acts on the information carried by assessments

### 3.1 An exact identity: depths add evidence on the log-odds scale

For full strengths the reputation map has a separable log-odds form (proof in the SI section):

$$\ln\frac{\mathscr R(u)}{1-\mathscr R(u)}=\ln\frac uv+T_{k_1}(v)-T_{k_2}(u),\qquad T_k(x)=\ln\sum_{j=0}^k x^{-j},$$

with per-state increments $\omega(x,k)=T_k-T_{k-1}=\ln[1+1/(x+\dots+x^k)]\in(\ln\tfrac1x,\ln(1+\tfrac1x)]$. The identity has three consequences:
- $\mathscr R$ increases strictly with $k_1$ and decreases strictly with $k_2$ at fixed input, which was previously shown only for the strengths.
- For a cooperator ($u_c$) and a defector ($u_d$), instantaneous updating separates the log-odds by $D^++D^-$, the evidence of one assessment. Each warning state adds approximately $D^-$ and each recovery state approximately $D^+$, exactly in the limit of long paths. **On the log-odds scale a state is worth one more assessment of the kind it filters.**
- Payoffs, however, depend on reputations themselves. Adding a warning state multiplies a cooperator's odds of being regarded as bad by about $v_c$, but multiplies a defector's odds of being regarded as good by about $1/v_d$. The first gain saturates once cooperators are classified correctly; the second cost does not.

### 3.2 Evidence balance

In the regime of rare misleading assessments, $\epsilon_c\approx(k_2+1)v_c^{k_1+1}$ and $\epsilon_d\approx(k_1+1)u_d^{k_2+1}$. Minimizing their sum at fixed $K$ gives (Proposition in the SI section)

$$(k_1+1)\ln\frac1{v_c}\approx(k_2+1)\ln\frac1{u_d}\quad\Longrightarrow\quad \frac{k_1+1}{k_2+1}\to\frac{\ln(1/u_d)}{\ln(1/v_c)} .$$

Both reversals then require runs of contrary evidence that are equally improbable for the type that does not deserve them. When the appropriate assessments are near certain, this becomes $(k_1+1)D^-\approx(k_2+1)D^+$: **equal log-likelihood thresholds for loss and recovery**, as in a sequential test with symmetric thresholds. The number of consecutive assessments required of each kind is inversely proportional to its diagnostic value.

With the assessment probabilities of the identical environment, the predicted share of states on the warning path is 0.79 (SC, SH), 0.50 (SJ) and 0.24 (SS). The leading-order minimiser reproduces the exact optimum at fixed inputs in 30 of 32 combinations of norm and $K\le8$.

### 3.3 Weak inertia

For $k_1=k_2=1$ the map is exactly linear in the strengths, $\mathscr R(u)=u+g(u)(\alpha u-\beta v)$ with $g(u)=uv/(1-uv)$. At fixed inputs, tolerance is the better first step if and only if $\tfrac12[g(u_{\rm ALLC})+g(u_{\rm DISC})]>g(u_{\rm ALLD})$: cooperators' assessments must be more variable than defectors'. For one cooperative type this is again $\mathrm{LR}^+>\mathrm{LR}^-$.

### 3.4 Test: diagnosticity alone versus the self-consistent optimum

The table gives the optimal tolerance depth $k_1^*$ for $K=1,\dots,8$ (Fig. R2c; `data/a3_best_allocations_by_objective.csv`).

| Norm | separation, assessments of the identical environment (diagnosticity only) | separation, self-consistent | mean cooperation (Fig. 4) |
|---|---|---|---|
| SC | 1 2 2 3 4 5 6 6 | 1 2 2 3 4 5 6 6 | 1 2 3 4 5 6 7 8 |
| SH | 1 2 3 3 4 5 6 6 | 1 2 3 4 4 5 6 6 | 1 2 3 4 5 6 7 8 |
| SJ | **0 1 1 2 2 3 3 4** | **1 2 2 3 3 3 4 4** | 1 2 2 3 3 4 4 5 |
| SS | 0 0 1 1 1 1 2 2 | 0 1 1 1 1 1 2 2 | 0 1 1 1 1 1 2 2 |

The finite-population simulations (ED Fig. 1, 30 runs) select exactly the self-consistent mean-field optimum at every $K\le6$ for all four norms.

**Diagnosticity alone predicts the separation-optimal direction for SC, SH and SS, but not for SJ.** For SJ it predicts balanced or strictness-leaning allocations, whereas the self-consistent optimum has one more warning state at five of the eight depths. The SJ allocations favoured by diagnosticity alone, for example (3,4), collapse self-consistently into inverted states ($\Delta r=-0.15$ for (3,4); Fig. R2a).

---

## 4. Direct effects and feedback

### 4.1 Decomposition

For every architecture with $K\le7$ we compared adding one warning state with adding one recovery state, directly and self-consistently (`data/a2_increments.csv`).

| Norm | bases where the direct effect predicts the self-consistent preference | direction of reversals |
|---|---|---|
| SC | 36/36 | — |
| SH | 20/21 non-collapsed bases | 1 reversal, towards tolerance |
| SJ | 19/33 non-degenerate bases (3 symmetric bases have zero direct effect) | 14 reversals, all towards tolerance |
| SS | 35/36 | 1 reversal, towards tolerance |

Under SJ the direct effect never favours the warning state, but self-consistently the warning state is preferred at 17 of 36 bases. **Every reversal by feedback is towards tolerance**, and the same holds across the whole $(p,q)$ plane (Section 5.3).

### 4.2 Whose reputation changes? Protection of cooperators versus exclusion of defectors

Fig. R3a,b shows $r_{\rm ALLC}$, $r_{\rm DISC}$ and $r_{\rm ALLD}$ along the tolerance path $(k,0)$ and the strictness path $(1,k)$, self-consistently (solid) and with inputs frozen at the start of the path (dashed).
- **SC.** Tolerance protects DISC, whose justified refusals are condemned, and feedback amplifies this through the DISC–DISC coupling ($u_R'=\kappa$). ALLC and ALLD have constant inputs under SC, so all their changes are direct. ALLD's error-acquired good standing grows linearly with $k_1$ ($r_{\rm ALLD}\approx(k_1+1)e_2$). Strictness lowers ALLD to zero but collapses DISC.
- **SH.** Starting from the all-bad state, the direct effect of tolerance is tiny; the jump at $k_1=2$ is entirely feedback, an escape from the all-bad trap. Any recovery state collapses everyone to bad standing again.
- **SJ.** Tolerance protects cooperators and, through feedback, lowers ALLD's reputation at first, although its direct effect on ALLD is positive. Strictness collapses ALLC and makes ALLD's reputation rise (inversion), although its direct effect on ALLD is negative.
- **SS.** Tolerance's direct leak to ALLD is large (0.30 → 0.96 at $k_1=8$) and feedback absorbs part of it (→ 0.68). Strictness excludes ALLD almost entirely directly, while cooperators are barely affected. The direct cost to DISC (0.98 → 0.83 at $k_2=8$) is undone by feedback (0.98), because unambiguously bad defectors produce less disagreement.

The table attributes the gain in separation from instantaneous updating to the selected architecture (Fig. R3c; `data/a2_attribution_selected.csv`). The values are self-consistent, with the direct part in brackets.

| Norm | protection of cooperators, $\tfrac12(\Delta r_{\rm ALLC}+\Delta r_{\rm DISC})$ | exclusion of defectors, $-\Delta r_{\rm ALLD}$ |
|---|---|---|
| SC (2,0) | **+0.260** (+0.210) | −0.039 (−0.039) |
| SH (3,0) | **+0.950** (+0.095) | −0.058 (−0.058) |
| SJ (4,3) | **+0.487** (+0.174) | **+0.393** (−0.174) |
| SS (1,2) | +0.084 (+0.052) | **+0.225** (+0.238) |

The answer is norm-specific:
- under SC and SH, the improvement is protection of cooperators;
- under SS it is mainly exclusion of defectors;
- under SJ it is both, and the exclusion of defectors is entirely a feedback effect. At fixed inputs, the selected SJ architecture would *raise* ALLD's reputation, but by keeping recipients in good standing it removes the occasions on which SJ approves ALLD's refusals.

### 4.3 Mathematical structure of the feedback

At a regular stationary state, a change $\delta\mathscr R$ of the map changes reputations by $\delta\boldsymbol r=(\mathbf I-\mathrm DJ)^{-1}\delta\mathscr R(\boldsymbol u^*)$, with $\mathrm D=\mathrm{diag}\,\mathscr R'(u_I^*)$ and $J_{IJ}=\partial u_I/\partial r_J=f_J\,\{\Phi_C',\ \Phi_D',\ u_R'(r_J)\}$ for ALLC, ALLD and DISC. Three channels follow.

1. **Cooperator channel** $\Phi_C'\propto(1-e_1)(1-p)-e_1q$, positive under SH ($\kappa$) and SJ ($0.92$), zero under SC and $-0.02$ under SS. If recipients lose standing, ALLC is condemned more often for helping them, so a loss of standing is self-reinforcing.
2. **Defector channel** $\Phi_D'=-(1-2e_2)q$, nonzero under SJ and SS. If recipients lose standing, ALLD is approved more often for refusing them, so strictness's exclusion of defectors is self-limiting while tolerance excludes them indirectly.
3. **Discriminator channel** $u_R'(r)=\Delta\Phi(r)+r\Phi_C'+(1-r)\Phi_D'$, which equals $\kappa$ under SC and $2\kappa r$ under SH. Under SJ ($\approx1.86$ at $r=1$) and SS ($0.92$) it changes sign near $r\approx0.5$.

The **same slopes** $\Phi_C'$ and $\Phi_D'$ govern the base-rate sensitivity of diagnostic value (Section 2.3). The norm feature that makes an assessment uninformative when bad standing is common is the feature that couples it to the reputational environment, so diagnosticity and feedback are two faces of the same norm property.

**Floor of discriminators' assessments.** Since $u_{\rm DISC}$ is always an average of $u_R(r_J)$, $u_{\rm DISC}\ge u_{\min}=\min_r u_R(r)$ in every composition, and every stationary state has $r_{\rm DISC}^*\ge\mathscr R(u_{\min})$. The floor is
- $e_2=0.02$ under SC and SH (an all-bad trap is possible);
- $\approx0.5$ under SJ (the uninformative symmetric state; $u_R(1/2)=1/2$ exactly);
- $1-e_2-(1-2e_2)^2/(4\kappa)=0.735$ under SS;
- for $q=1$, $u_R(1/2)=\tfrac12+\kappa p/4$.

Low-reputation equilibria and the folds at which a high-reputation branch ends require a low floor, and strictness deepens them: $\mathscr R(u_{\min})=0.059$ for SC (2,0) but $8\times10^{-4}$ for SC (1,1). Among the 45 architectures with $K\le8$, the all-good ALLD–DISC edge branch ends at a fold for 25 (SC), 26 (SH), 11 (SJ) and **0 (SS)**.

---

## 5. Why Simple Standing is different

### 5.1 SS and SJ side by side

| | Stern Judging $(p,q)=(0,1)$ | Simple Standing $(1,1)$ |
|---|---|---|
| Refusal of a recipient in bad standing | approved → ALLD's positive assessments $\propto\bar b$ | approved → same |
| Help to a recipient in bad standing | **condemned** → ALLC's negative assessments $\propto\bar b$; DISC condemned at both kinds of disagreement | **approved** → cooperators condemned only by error or one kind of disagreement |
| Diagnostic value (identical env.) | $D^+=0.87$, $D^-=1.25$ (ALLC: 0.65 both) | $D^+=1.05$, $D^-=3.00$ |
| Cooperator feedback $\Phi_C'$ | 0.92 (self-reinforcing loss of standing) | −0.02 (none) |
| Floor $u_{\min}$ | 0.50 (symmetric and inverted states exist) | 0.735 |
| Edge folds ($K\le8$) | 11 of 45 | 0 of 45 |
| Optimal direction, diagnosticity only | balanced to strictness | strictness |
| Optimal direction, self-consistent | slightly tolerance-leaning | strictness |

Under SS, strictness filters the least diagnostic assessments, the cheap approvals of ALLD, without any risk of a self-reinforcing loss of standing. It also protects discriminators by making defectors unambiguously bad, which reduces disagreement about them. A short warning path ($k_1=1$, sometimes 2) is still needed because errors make isolated negative assessments of cooperators inevitable (Section 2.3). SS is the only norm whose separation-optimal and cooperation-optimal allocations coincide at every $K$.

### 5.2 Interpolating from SJ to SS ($q=1$)

Increasing $p$ changes only the treatment of help to recipients in bad standing. It leaves ALLD's assessments unchanged, lowers ALLC's misleading negative assessments, weakens the cooperator feedback channel linearly ($\Phi_C'$ from 0.92 to −0.02) and raises the floor from 0.50 to 0.735 (Fig. R4a,b). Edge folds disappear for $p\ge0.65$ (Fig. R4c). The scan covers 21 values of $p$ and all 45 allocations with $K\le8$, with evolutionary runs identical in settings to Fig. 4 (`data/scan_interp.csv`).

**Result.** The optimal tolerance depth decreases monotonically in $p$ for every objective and every $K$ (Fig. R4e–h). The mean optimal share $k_1^*/K$ over $K=1,\dots,8$ (Fig. R4d) is:

| Objective | share at $p=0$ (SJ) | share at $p=1$ (SS) | crosses ½ between |
|---|---|---|---|
| separation, identical environment (diagnosticity only) | 0.40 | 0.19 | never above ½ |
| separation, self-consistent | 0.70 | 0.25 | $p=0.50$ and $0.55$ |
| cooperative basin | 0.74 | 0.23 | $0.55$ and $0.60$ |
| mean cooperation | 0.74 | 0.25 | $0.60$ and $0.65$ |
| ALLD–DISC edge threshold | 0.78 | 0.42 | $0.75$ and $0.80$ |

The smallest $p$ at which the optimum puts fewer states on the warning path than on the recovery path ($k_1^*<k_2^*$) depends on $K$:

| $K$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| diagnosticity only | 0 | 0.70 | 0 | 0.30 | 0 | 0.20 | 0 | 0.20 |
| separation | 0.95 | – | 0.55 | 0.70 | 0.30 | 0.45 | 0.15 | 0.30 |
| mean cooperation | 1.00 | – | 0.65 | 0.80 | 0.45 | 0.60 | 0.35 | 0.45 |

At $K=2$ the optimum never becomes strictness-dominated; at large $p$ it is (1,1).

**Interpretation.**
- The switch from tolerance- to strictness-dominated updating is not a discrete property of SS. It occurs at intermediate $p$, earlier for larger $K$, because larger depths produce more discriminating states in which bad standing is rarer and feedback weaker.
- Diagnosticity alone would put the whole family on the strictness side. The tolerance-leaning optimum at small $p$ is the feedback through the cooperator channel: the shift relative to the fixed-input optimum is 0.30 at $p=0$ and 0.06 at $p=1$.
- The cooperation objective switches later than separation, because it also penalizes architectures whose high-reputation branch folds (Section 6).
- Local protection of pure DISC follows the **same pattern for every $p$**: protected if and only if $k_1\ge2$ or $(k_1,k_2)\in\{(1,0),(1,1)\}$.

### 5.3 The whole norm plane

The mean-field statics were computed on a $21\times21$ grid of $(p,q)$ for all allocations with $K\le8$ (`data/a4_pq_meanfield.csv`, Fig. R5).
- **Diagnosticity predicts the direct effect.** With assessments of the identical environment, the optimum is tolerance-dominated where $D^+>D^-$ and strictness-dominated where $D^+<D^-$, for 98.6% of norms (Fig. R5a,d).
- **Feedback never favours strictness.** The self-consistent optimal share is at least the fixed-input share for every norm (mean shift +0.13). The direction is reversed, towards tolerance, for 156 of 441 norms, concentrated at large $q$ and small $p$, where the cooperator channel is strong (Fig. R5c,e).
- **Strictness-dominated updating is optimal only near SS**, for $p\ge0.55$ and $q\ge0.65$ (Fig. R5e). It requires both that refusals of recipients in bad standing are approved, so that positive assessments are cheap, and that help to them is approved, so that negative assessments are informative and loss of standing does not reinforce itself.
- **Cooperation follows.** On a 6×6 grid with $K=3$ and $5$ (`data/scan_pq.csv`, Fig. R5f), the cooperation-optimal tolerance depth is never smaller than the diagnosticity-only one, and it is larger at 23 ($K=3$) and 27 ($K=5$) of the 36 norms. A strictness-dominated cooperation optimum occurs only for $p\ge0.6$ and $q\ge0.6$ (4 norms at $K=3$, 7 at $K=5$), whereas diagnosticity alone gives one at 16 of the 36 norms. The fold-free separation optimum matches the cooperation optimum at 31 ($K=3$) and 28 ($K=5$) of the 36 norms. Where they differ, cooperation favours one more warning state.

---

## 6. Different objectives favour different allocations

- **Separation versus cooperation.** The separation-optimal and cooperation-optimal allocations coincide in 20 of 32 combinations of norm and $K\le8$, including all eight under SS. Where they differ (SC for $K\ge3$, SH for $K\ge5$, SJ for $K=6,8$), the separation-optimal architecture has one more recovery state. Its all-good ALLD–DISC edge branch then ends at a fold far from ALLD, for example $f^*=0.60$ for SC (3,1) against 0.06 for SC (4,0) (Fig. R2b).
  - Restricting the separation criterion to architectures without such a fold reproduces the cooperation optimum in **all 29** combinations in which a fold-free architecture with non-negligible separation exists. The exceptions are SH with $K\le3$, where every cooperative architecture has a fold.
  - Separation at equal frequencies registers the diagnostic benefit of the extra recovery state but not the low-reputation trap it creates in discriminator-rich compositions, which the cooperation objective integrates over.
- **Basins.** Basin size and mean cooperation select the same allocation in all but one combination (SS, $K=7$, where they differ by one state).
- **Edge threshold.** The edge threshold favours slightly more tolerance than mean cooperation (Fig. R4h), because it ignores the ALLC–DISC competition, which under SS penalizes tolerance (ALLC invades when the reputational gain from extra cooperation is large).
- **Local stability.** Local protection of pure DISC is norm-independent and requires warning states (ED Fig. 7; Section 5.2), in line with the convergence of all norms when bad standing is rare (Section 2.3). It is therefore a different property from the norm-specific direction of asymmetry, which is decided in compositions with many defectors.

---

## 7. Relation to empirical studies of asymmetric impression updating

**Negativity bias.** Adults and young children attend to, and are influenced more by, negative than by positive social information (Vaish, Grossmann & Woodward 2008). In moral impression formation, negative behaviour changes a favourable impression more than positive behaviour changes an unfavourable one. Expressed in our terms, good standing is lost quickly and regained slowly ($k_1<k_2$).

**Diagnosticity account.** Reeder & Brewer (1979) and Skowronski & Carlston (1989) explain such asymmetries by the diagnostic value of behaviour. Immoral people sometimes behave morally, but moral people rarely behave immorally, so immoral acts are diagnostic. In the ability domain the asymmetry reverses: skilled performance cannot be produced by incompetent people, so positive information is diagnostic. Mende-Siedlecki, Baron & Todorov (2013) showed that updating follows this domain-specific diagnosticity, which tracks the perceived frequency of behaviours, and that it is reflected in neural activity during updating.

**Correspondence with our results.** In the model, the probability that a type receives a given assessment plays the role of the perceived frequency of a behaviour:
- **SS has the structure of the morality domain.** Cooperators rarely do anything that SS condemns, but defectors often do something it approves, namely refuse recipients in bad standing. Negative assessments are diagnostic and the favourable allocation is the negativity-biased one, $k_2>k_1$.
- **SC and SH have the structure of the ability domain.** Defectors cannot earn approval except by error, but cooperators are often condemned for norm-consistent acts (justified refusals, help to recipients in bad standing). Positive assessments are diagnostic and the favourable allocation is tolerance-dominated.
- The evidence-balance result gives this correspondence a quantitative form. In the regime where it applies, each kind of assessment should be weighted in proportion to its log-likelihood ratio, as a Bayesian observer would do with symmetric thresholds for revising good and bad impressions.

**Volatility of bad impressions.** Siegel, Mathys, Rutledge & Crockett (2018) found that people form more uncertain, and therefore more readily updated, beliefs about bad agents than about good agents, while clinging to good impressions. They interpret this as a mechanism that could facilitate forgiveness when bad impressions are mistaken. This pattern resembles the tolerance-dominated asymmetry favoured under SC, SH and SJ in our model, where good standing is protected against isolated negative assessments and bad standing is left comparatively easy to revise. In the model its benefit arises from the same source the authors point to: negative assessments of cooperators are frequent because of errors and of norm-consistent condemnations that do not reflect a defective strategy.

**Important distinctions.**
1. **Descriptive versus normative.** The empirical studies describe how people update impressions. The model identifies which updating rules favour discrimination and cooperation under a given norm. That some human asymmetries resemble favourable rules under some norms does not show that humans adapt their updating to prevailing norms, a question the manuscript already flags as open.
2. **Diagnostic value is endogenous in the model.** It depends on the norm, on errors and on the reputational environment: the prevalence of bad standing, disagreement and the population composition. The empirical diagnosticity account treats the diagnostic value of a behaviour as given by its perceived frequency. Our results imply that the same updating rule can be favourable early, when defectors are common, and irrelevant or different near a cooperative equilibrium, when bad standing is rare and all norms converge.
3. **Feedback has no counterpart in individual impression-formation tasks.** In a population, the impressions formed determine who is helped and how subsequent actions are judged. Under SJ this feedback overrides diagnosticity, so a diagnosticity-based prediction fails for that norm.
4. **Updating mechanism.** The inertial record counts consecutive assessments; it is not a Bayesian learner. The evidence balance shows when it behaves like a sequential test with symmetric log-likelihood thresholds. The behavioural sensitivity $\alpha<1$ of Fig. 5, which lets negative assessments affect treatment before standing is revised, is a separate form of negativity that concerns behaviour, not revision.

**Testable implications.**
- If people's updating asymmetries track diagnosticity, they should depend on the evaluative standard in force. Under a standard that approves refusing to help people of bad reputation, positive behaviour of others becomes less diagnostic, and people should become slower to restore good impressions.
- Impression formation in groups with many defectors, where bad standing is common, should show larger asymmetries than in cooperative groups.

---

## 8. Conditions, counterexamples and limitations

- **When the diagnosticity interpretation holds.** It predicts the direction of the allocation that maximizes separation at fixed assessment inputs for almost all norms (98.6%), and the self-consistent and cooperation-optimal directions whenever feedback is weak: SC, SH (where both effects point the same way) and SS.
- **Counterexample: SJ.** The diagnostic values of positive and negative assessments are similar (ALLC mirrors ALLD), with negative assessments slightly more diagnostic overall. Diagnosticity alone predicts balanced-to-strictness allocations, but feedback makes the favourable allocations tolerance-leaning.
- **Counterexample: SH at large depths.** The direct effect of adding a recovery state to (3,0) improves separation (+0.05), but self-consistently it collapses all reputations (−0.91).
- **Objectives differ.** Separation, cooperation, basins, edge thresholds and local stability are not interchangeable. The cooperation optimum is the separation optimum restricted to fold-free architectures; local stability is norm-independent.
- **Feedback always favours tolerance in this model**, through the cooperator and discriminator channels (self-reinforcing loss of standing). This conclusion rests on the second-order norms considered. Norms that condemn refusals of recipients in good standing less (not considered here) could change it.
- **Parameter dependence.** Separation and diagnostic value do not depend on $b/c$; cooperation does. Errors enter through the floors $e_2$ (misleading positives of ALLD) and $1-\varepsilon$ (misleading negatives of cooperators). The universal preference for at least one warning state is driven by implementation errors ($e_1>0$; Proposition on convergence). Results are for $e_1=e_2=0.02$; the error dependence of the switch point was not scanned.
- **Model scope.** These are mean-field results with conditionally independent private images, full strengths and three strategies. The finite-population simulations confirm the separation-optimal allocations of the four norms at every $K\le6$ and, along the interpolation, at $p=0,0.25,0.5,0.75,1$ for every $K\le6$ (30 of 30 optimal allocations identical; largest difference in separation 0.019, median 0.004). Temporal correlations and other updating rules (stepwise reset, aggregation, scores) were not analysed here.

---

## 9. Reproducibility

All code is in `analysis/norm_asymmetry/code` and uses the verified engine (`verified/engine/irsim.c`) without modification. The engine reproduces the published Fig. 4 values to about $10^{-9}$, and the library reproduces SI Table S-thresholds exactly.

| Script | Output (in `data/`) | Runtime (4 cores) |
|---|---|---|
| `a1_diagnosticity.py` | assessment probabilities, causes and likelihood ratios: identical environments, base-rate family, stationary states (four norms; SJ→SS family) | < 1 min |
| `a2_direct_feedback.py` | direct, feedback and total effects of each unit change ($K\le7$); depth sweeps; linear-response matrices | < 1 min |
| `a3_objectives.py` | all objectives for the four norms, $K\le8$ | ~1 min |
| `scans.py interp` | SJ→SS family, 21 values of $p$ × 45 allocations: statics and evolution (512 starts each) | ~1.5 h |
| `scans.py pq` | 6×6 grid of $(p,q)$, $K\in\{0,3,5\}$: statics and evolution | ~1 h |
| `a4_pq_meanfield.py` | 21×21 grid of $(p,q)$ × 45 allocations: mean-field statics | ~15 min |
| `a5_interp_summary.py` | optimal allocations per objective and switch points along the family | seconds |
| `ibs.py` | individual-based check along the family ($p=0,0.25,0.5,0.75,1$; $K\le6$; 5 runs) | ~20 min |
| `fig_*.py` | figures R1–R5 (PDF, SVG, PNG) | seconds |

Outcome checks: in the evolutionary scans, every condition with $K\ge1$ passes the gap check that separates cooperative from defective outcomes; the only failure is one instantaneous-updating condition of the norm plane ($p=q=0.2$). A few trajectories reach the integration cap of $4\times10^4$ time units, in 6 conditions of the norm plane and 2 of the interpolation, because the dynamics are slow near invasion thresholds. As documented for the verified engine, this does not change the outcome classification.

---

## Figure captions

**Fig. R1 | Sources and diagnostic value of assessments under the four norms.**
**a**, Probability of a misleading assessment (negative for ALLC and DISC, positive for ALLD), decomposed by cause:
- implementation or assessment error (grey);
- DISC refusing a recipient that the observer regards as good (disagreement);
- condemnation of refusing a recipient in bad standing (justified defection);
- condemnation of helping a recipient in bad standing;
- approval of ALLD refusing a recipient in bad standing.

Left groups use an identical, perfectly discriminating environment (equal frequencies, cooperators good, ALLD bad); right groups use each norm's self-consistent stationary state at its selected depths.
**b**, Log-likelihood ratios of a positive ($D^+$) and a negative ($D^-$) assessment for cooperative strategies against ALLD, in perfectly discriminating populations with frequency $f_{\rm ALLD}$ of defectors (ALLC:DISC = 1:1). As $f_{\rm ALLD}\to0$ the four norms coincide, with $D^+>D^-$ because of implementation errors.
**c**, $D^+$ against $D^-$ in the self-consistent stationary states at equal frequencies for all architectures with $K\le8$, coloured by the share $k_1/K$ of states on the warning path. Squares mark instantaneous updating, stars the selected architectures, and the dashed line equal diagnostic value. Collapsed (SH), symmetric (SJ) and inverted (SJ, negative values) states carry no or misleading information.
Parameters $e_1=e_2=0.02$, $\alpha=\beta=1$.

**Fig. R2 | Diagnostic value predicts the direction of the separation-optimal allocation except where feedback intervenes, and cooperation additionally penalizes reputation folds.**
**a**, Separation $\Delta r$ at equal frequencies for all allocations of $K=6$:
- with the assessment probabilities of the identical environment (grey dashed; diagnostic value only);
- self-consistently in the mean field (blue);
- in finite populations (open circles; ED Fig. 1, 30 runs; under SH (4,2) the finite populations settle on the all-bad branch).

**b**, Mean realized cooperation over 512 initial compositions for the same allocations (Fig. 4 data). Open squares mark allocations whose all-good ALLD–DISC edge branch ends at a fold.
**c**, Optimal tolerance depth $k_1^*$ at each total depth for four objectives: separation with identical-environment assessments, self-consistent separation, separation restricted to fold-free architectures, and mean cooperation. The dotted line marks balanced allocations.
Parameters $b/c=5$, $e_1=e_2=0.02$, $\alpha=\beta=1$.

**Fig. R3 | Direct and feedback effects of tolerance and strictness depth.**
**a**, **b**, Reputations of ALLC, DISC and ALLD at equal frequencies along the tolerance path $(k_1,0)$ (**a**) and the strictness path $(1,k_2)$ (**b**). Solid lines are self-consistent. Dashed lines keep the assessment probabilities fixed at those of the first architecture of the path, $(0,0)$ in **a** and $(1,0)$ in **b**. Where dashed lines are not visible they coincide with other curves: under SC, ALLC and ALLD have constant inputs, so their direct and total curves coincide; under SJ, instantaneous updating gives $u=1/2$ for every strategy, so the three direct curves in **a** coincide.
**c**, Gain in separation from $(0,0)$ or $(1,1)$ to the selected architecture, decomposed into protection of cooperative strategies and exclusion of defectors, directly (hatched) and including feedback (filled).
Parameters $e_1=e_2=0.02$, $\alpha=\beta=1$.

**Fig. R4 | From Stern Judging to Simple Standing.** The norm is extended continuously with $q=1$ and $0\le p\le1$, where $p$ is the probability that helping a recipient regarded as bad is approved.
**a**, Diagnostic value of positive and negative assessments in the identical environment.
**b**, Floor $u_{\min}$ of the positive-assessment probability of discriminators over all reputational environments.
**c**, Number of architectures with $K\le8$ whose all-good ALLD–DISC edge branch ends at a fold, or whose homogeneous-DISC resident is bistable.
**d**, Mean over $K=1,\dots,8$ of the optimal share $k_1^*/K$ for separation with identical-environment assessments, self-consistent separation and mean cooperation.
**e–h**, Optimal allocation at each $p$ and $K$ for separation with identical-environment assessments (**e**), self-consistent separation (**f**), mean cooperation over 512 initial compositions (**g**) and the ALLD–DISC edge threshold (**h**). Colour gives $k_1^*/K$ and numbers give $k_1^*$ at every other value of $p$. Local protection of pure DISC follows the same pattern at every $p$ (not shown).
Parameters $b/c=5$, $e_1=e_2=0.02$, $\alpha=\beta=1$.

**Fig. R5 | The plane of second-order norms.** $p$ and $q$ are the probabilities that helping and refusing a recipient regarded as bad are approved; the four classical norms are the corners.
**a**, Diagnostic asymmetry $D^+-D^-$ in the identical environment (line: zero).
**b**, Floor $u_{\min}$ of discriminators' assessments.
**c**, Shift of the optimal share $k_1^*/K$ (mean over $K=1,\dots,8$) produced by feedback: self-consistent minus fixed-input optimum.
**d**, **e**, Mean optimal share for separation with identical-environment assessments (**d**) and self-consistently (**e**) on a $21\times21$ grid (line: share ½).
**f**, The same for mean cooperation at $K=3$ and $5$ on a $6\times6$ grid.
Parameters $b/c=5$, $e_1=e_2=0.02$, $\alpha=\beta=1$.

---

## References used in this report

- Mende-Siedlecki P, Baron SG, Todorov A (2013) Diagnostic value underlies asymmetric updating of impressions in the morality and ability domains. *J Neurosci* 33:19406–19415. doi:10.1523/JNEUROSCI.2334-13.2013
- Reeder GD, Brewer MB (1979) A schematic model of dispositional attribution in interpersonal perception. *Psychol Rev* 86:61–79.
- Siegel JZ, Mathys C, Rutledge RB, Crockett MJ (2018) Beliefs about bad people are volatile. *Nat Hum Behav* 2:750–756. doi:10.1038/s41562-018-0425-1
- Skowronski JJ, Carlston DE (1989) Negativity and extremity biases in impression formation: a review of explanations. *Psychol Bull* 105:131–142.
- Vaish A, Grossmann T, Woodward A (2008) Not all emotions are created equal: the negativity bias in social-emotional development. *Psychol Bull* 134:383–403. doi:10.1037/0033-2909.134.3.383

The characterisations of the three empirical studies were checked against their published abstracts and summaries. The full texts could not be retrieved from this environment, so quotations should be checked against the papers before submission.

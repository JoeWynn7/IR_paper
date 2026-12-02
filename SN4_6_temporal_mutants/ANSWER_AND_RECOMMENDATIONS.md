# Temporally correlated mutants: answer to Christian and recommendations

## Christian's question

> Suppose I'm SJ and parameters are such that I am stable against O-DISC with δ = 0.5. Would that also imply I'm stable against a mutant who just unconditionally switches between cooperation and defection in every other round?

**Short answer.** In our model (solitary observation, large population) the answer is yes, apart from a negligible band of benefit-to-cost ratios. The reason is not obvious. Each observer witnesses only a random fraction θ = 1/n_obs of the mutant's interactions. The actions one observer sees are again a Markov chain, but with correlation λ_θ = −θ/(2 − θ), which tends to 0 as the population grows. Alternation therefore becomes invisible. The alternator gets exactly the reputation of a mutant that cooperates independently with probability 1/2. By Lemma S5 that is the O-DISC mutant with δ_eq = 1 − 1/(2 r_R), slightly below 1/2.

**The two comparisons Christian's question mixes.**

1. **Same temporal structure, different mean.** The alternator (χ = 1/2) and O-DISC with δ = 1/2 (χ = r_R/2) differ only in mean cooperation once temporal structure is invisible. Resistance to O-DISC(1/2) implies resistance to the alternator except for b/c in [(r_R/2)/(r_R − R(u_{r_R/2})), (r_R − 1/2)/(r_R − R(u_{1/2}))). Here u_χ = Φ*_D + χΔΦ*. The band's width is of order 1 − r_R. For SJ (4,3) it is [1.396166, 1.396168) at α = 1 and [1.0699, 1.1018) at α = 0.8, far from b/c = 5.
2. **Same mean, different temporal structure.** The alternator and the independent mutant with χ = 1/2 are identical in the infinite-population limit. With 100 observers the alternator gains 0.003 in invasion payoff, a correction proportional to θ.

**Numbers (SJ (4,3), b/c = 5, e1 = e2 = 0.02, β = 1).**

| | α = 1 | α = 0.8 |
|---|---:|---:|
| Resident reputation r_R | 0.9999996 | 0.986509 |
| O-DISC δ = 1/2 | Λ = −1.291 | Λ = −1.812 |
| Alternator, solitary observation, N → ∞ (= independent χ = 1/2) | Λ = −1.291 | Λ = −1.721 |
| Alternator, 100 observers | Λ = −1.287 | Λ = −1.718 |
| Alternator, complete observation (reference model) | Λ = −3.435 | Λ = −3.102 |

Both mutants are excluded at both tolerance strengths. At α = 1, however, the resident is not stable against weaker O-DISC mutants (δ < 0.365 invades). Resistance to δ = 1/2 does not imply resistance to the O-DISC family; it implies resistance to the alternator because the two are effectively the same mutant.

**When would alternation matter?** Only if observers see most of an individual's actions. Under complete observation, alternation never lets warning states accumulate, but it also prevents the consecutive positive assessments that a recovery path requires. Under SJ (4,3) the second effect dominates: the alternator gets stuck in bad standing (reputation 0.21 instead of 0.64). Under Scoring (2,0), which has no recovery path, it invades at α = 1 (Λ = +0.40) although O-DISC(1/2) is excluded (Λ = −0.16). Christian's implication would fail there for 3.78 ≤ b/c < 25.6. This advantage disappears once θ < 0.27 and is absent under solitary observation in large populations.

A short paragraph for the response letter:

> Thank you for this question, which led us to add Supplementary Note 4.6. In our model each interaction is witnessed by a single randomly chosen observer, so a given observer sees only a fraction 1/n of another individual's interactions. The actions a single observer sees from an alternating mutant are then correlated only weakly, with correlation −1/(2n − 1), and in a large population the alternator obtains exactly the reputation of a mutant that cooperates independently with probability 1/2. That mutant is an O-DISC mutant with δ = 1 − 1/(2r*_R), just below 1/2. Resistance to O-DISC with δ = 1/2 therefore implies resistance to the alternator, except in a band of benefit-to-cost ratios of width O(1 − r*_R) (for SJ (4,3), 1.070 ≤ b/c < 1.102 at α = 0.8). More generally, any unconditional mutant whose behaviour is correlated over a fixed number of its own interactions is equivalent, in large populations, to an independent mutant with the same mean. Temporal structure matters only if behaviour changes on the time scale of reputation formation, where its effect is governed by the payoffs of ALLC and ALLD, or if observers witness most of an individual's actions. We characterize both cases and confirm the predictions with individual-based simulations.

## What is proven, what is numerical, what is conjectured

**Proven (Supplementary Note 4.6, Statements S14–S27):**
- The observed-sequence lemma.
- The augmented chain and its block (matrix) form, which generalizes Proposition S1.
- The time-average lemma, and the invasion payoff Λ_X = r_R − χ + (b/c)[ρ(χ, λ_θ) − r_R].
- No temporal effect without inertia.
- Equivalence to independent mutants as θ → 0, with the first-order correction; this extends to any finite-state unconditional behaviour, including periodic patterns.
- The alternator corollary.
- The fully persistent limit, which makes the payoff affine between ALLD and ALLC and ties persistent exploiters to the chord condition.
- A closed-form reputation map for Markov assessment inputs, with its duality.
- First-order equivalence of hidden-Markov and binary-Markov inputs (the routine exchange of limits is not written out).
- The near-good-standing asymptotics: spacing negative assessments helps and clustering hurts.
- No strict security under dense observation, conditional on the sign of ∂ρ/∂λ̃.
- The error-free bound: α ≤ 1 − c/b excludes every temporally structured unconditional mutant at every θ. As a by-product, β = 1 is not needed in Proposition S11.

**Numerical observations (grid calculations, b/c = 5 unless stated):**
- ∂ρ/∂λ̃ < 0 at χ = r_R at all 356 high-reputation residents of the eight architectures (101 α values).
- The persistent class (0 ≤ λ̃ < 1) leaves every secure interval of Table S5 unchanged, except SS (1,2) with α < 0.159219. There the chord condition fails and ALLC already invades.
- Under complete observation no selected architecture has a strictly secure α, except SC (2,0) at α = 0. Near α = 0.8 the largest payoff is 1.0–1.6 × 10⁻⁴ (SC, SH, SJ) or 5.9 × 10⁻³ (SS). At θ = 0.01 it is about 10⁻⁶ (SC, SH, SJ) or 6 × 10⁻⁵ (SS).
- Under complete observation, alternation pays only with short recovery paths and α = 1 (Table S10).

**Conjecture:** at high-reputation residents, the infimum of H over the persistent class is always attained at λ̃ = 0 or in the limit λ̃ → 1. It holds in every case computed but is not proven.

**Simulation validation.** The original event algorithm was extended only by adding mutants. Across 94 mutant groups, simulated reputations agree with the augmented chain evaluated with the empirical assessment probabilities: maximum difference 0.0066, median 0.0004, 95% within 2 SE, 98% within 3 SE. Payoffs from realized donations agree to within 0.034 (median 0.002).

## Recommendations for the main text

1. **No new main figure or main Results subsection.** The central finding is reassuring: under the paper's own solitary-observation assumption, temporal structure on the mutants' own interaction time scale cannot be exploited in large populations, and the O-DISC analysis already covers it. That is a robustness statement, best placed in the Supplement with a pointer from the main text.
2. **Add two sentences to the Results paragraph** that begins "Resistance to O-DISC should be distinguished…" (text in `latex/main_text_and_scope_edits.tex`, block 3). It states that alternating or otherwise temporally correlated unconditional mutants are equivalent to independent mutants with the same mean, and when temporal structure does matter.
3. **Revise the limitation sentence in the Discussion** (block 4). The current sentence says the analysis "does not account for temporally correlated … strategies". It should now say what is known: such strategies confer no advantage under solitary observation in large populations, but spacing defections can exploit the reset of warning paths when observers see most of an individual's actions. Resistance to history-dependent strategies remains open.
4. **Replace the SI paragraph "Scope of the invasion analysis"** at the end of 4.5 (block 1), and add one sentence to Methods (block 5) and the notation rows (block 6).
5. **One point worth stating explicitly** if the paper discusses design implications: the protection offered by full or high tolerance relies partly on sparse observation. With dense observation, the direct reset of warning paths rewards spacing defections. This is a natural direction for future work, not a claim of the present paper.

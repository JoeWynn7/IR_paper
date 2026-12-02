"""Q4: tolerance strength, opportunistic discriminators and secure intervals under both updating rules.

Architectures: one-step (1,1) (identical chains under both rules), the pairs selected for the main (direct-reset) model,
and the pairs selected by the same recognition criteria under stepwise updating (read from
../data/recognition/selected_architectures.csv when available). beta = 1, e1 = e2 = 0.02 throughout.

Outputs (../data/q4/)
  secure_intervals.csv     secure alpha intervals at b/c = 5 with boundary types, r_R(0.8), (b/c)_crit(0.8)
  alpha_profiles.csv       alpha grid: high-resident reputation, number of stable roots, H(0), H_min, delta_c (b/c = 5)
  odisc_curves_SJ.csv      Lambda(delta) for SJ (Fig. 5a analogue): one-step, (4,3) alpha = 1 and 0.8, both rules
  bc_alpha_boundaries.csv  lower boundary alpha_L (b/c-independent) and upper boundary alpha_U(b/c), b/c in [2, 8]
  generous_edge.csv        ALLC-DISC edge equilibria at alpha = 0.8 and the growth rate of rare ALLD (Table S5 analogue)
  errorfree_threshold.csv  error-free all-good resident: H_min versus 1 - alpha (Proposition S13 and its stepwise analogue)
"""
import os, sys, json
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import invasion_rules as IR
import irsim_rules as E

OUT = os.path.join(HERE, '..', 'data', 'q4')
SEL_RESET = {'SC': (2, 0), 'SH': (3, 0), 'SJ': (4, 3), 'SS': (1, 2)}
ALPHAS = np.round(np.linspace(0, 1, 401), 6)
BCS = np.linspace(2, 8, 61)


def stepwise_selected():
    p = os.path.join(HERE, '..', 'data', 'recognition', 'selected_architectures.csv')
    if not os.path.exists(p):
        return {}
    s = pd.read_csv(p)
    s = s[s.rule == 'stepwise'].dropna(subset=['k1'])
    return {r.norm: (int(r.k1), int(r.k2)) for r in s.itertuples()}


def cases():
    out = []
    step = stepwise_selected()
    for norm in SEL_RESET:
        archs = {('one_step', 1, 1)}
        archs.add(('reset_selected', *SEL_RESET[norm]))
        if norm in step:
            archs.add(('stepwise_selected', *step[norm]))
        for label, k1, k2 in sorted(archs):
            for rule in ('reset', 'stepwise'):
                out.append((norm, label, k1, k2, rule))
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    C = cases()
    # 1. secure intervals at b/c = 5 and reference point alpha = 0.8
    rows = []
    for norm, label, k1, k2, rule in C:
        ints, _ = IR.secure_intervals(norm, k1, k2, 1.0, rule, 5.0, n_grid=201)
        rec = IR.Record(k1, k2, 0.8, 1.0, rule)
        res = IR.resident(norm, rec)
        o = IR.odisc(norm, rec, res=res)
        base = dict(norm=norm, architecture=label, k1=k1, k2=k2, rule=rule, b_over_c=5.0,
                    r_R_08=res['r_R'], n_stable_08=res['n_stable'], H_min_08=o['H_min'], secure_08=o['secure'],
                    bc_crit_08=o['b_over_c_critical'], delta_c_08=o['delta_c'])
        if not ints:
            rows.append(dict(base, alpha_lower=np.nan, alpha_upper=np.nan, width=0.0, n_intervals=0))
        for I in ints:
            rL = IR.security_state(norm, k1, k2, min(1.0, I['alpha_lower'] + 1e-9), 1.0, rule)['r_R']
            rU = IR.security_state(norm, k1, k2, I['alpha_upper'] - 1e-9 if I['alpha_upper'] > 0 else 0.0, 1.0, rule)['r_R']
            rows.append(dict(base, **I, r_at_lower=rL, r_at_upper=rU, width=I['alpha_upper'] - I['alpha_lower'],
                             n_intervals=len(ints)))
        print('secure', norm, label, (k1, k2), rule, [(round(I['alpha_lower'], 6), I['lower_type'], round(I['alpha_upper'], 6),
                                                     I['upper_type']) for I in ints], flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, 'secure_intervals.csv'), index=False)

    # 2. alpha profiles
    prof = []
    for norm, label, k1, k2, rule in C:
        for a in ALPHAS:
            s = IR.security_state(norm, k1, k2, float(a), 1.0, rule, 5.0)
            prof.append(dict(norm=norm, architecture=label, k1=k1, k2=k2, rule=rule, alpha=float(a), **{k: s[k] for k in
                        ('r_R', 'H_min', 'H0', 'delta_c', 'secure')}, delta_at_Hmin=s.get('delta_at_Hmin', np.nan),
                        n_stable=s.get('n_stable', 0)))
    prof = pd.DataFrame(prof)
    prof.to_csv(os.path.join(OUT, 'alpha_profiles.csv'), index=False)

    # 3. Fig. 5a analogue: O-DISC invasion payoff for Stern Judging
    curves = []
    for label, (k1, k2, a) in {'one_step': (1, 1, 1.0), 'multistep_full': (4, 3, 1.0), 'multistep_adjusted': (4, 3, 0.8)}.items():
        for rule in ('reset', 'stepwise'):
            o = IR.odisc('SJ', IR.Record(k1, k2, a, 1.0, rule))
            curves.append(pd.DataFrame(dict(norm='SJ', mechanism=label, rule=rule, k1=k1, k2=k2, alpha=a, delta=o['delta'],
                                            Lambda=o['Lambda'], H=o['H'], r_R=o['r_R'], delta_c=o['delta_c'],
                                            secure=o['secure'])))
    pd.concat(curves).to_csv(os.path.join(OUT, 'odisc_curves_SJ.csv'), index=False)

    # 4. b/c dependence: secure iff alpha above the fold (resident exists) and b/c >= 1/H_min(alpha)
    bnd = []
    for (norm, label, k1, k2, rule), g in prof.groupby(['norm', 'architecture', 'k1', 'k2', 'rule'], sort=False):
        g = g.sort_values('alpha')
        a, H, r = g.alpha.to_numpy(), g.H_min.to_numpy(), g.r_R.to_numpy()
        # high branch: contiguous alpha range ending at alpha = 1 without a jump of r_R
        jumps = np.flatnonzero(np.abs(np.diff(r)) > 0.05)
        start = jumps[-1] + 1 if len(jumps) else 0
        for bc in BCS:
            ok = np.zeros_like(a, bool)
            ok[start:] = bc * H[start:] >= 1 - 1e-10
            if start == 0:
                ok[:] = bc * H >= 1 - 1e-10
            idx = np.flatnonzero(ok)
            bnd.append(dict(norm=norm, architecture=label, k1=k1, k2=k2, rule=rule, b_over_c=bc,
                            alpha_lower=float(a[idx[0]]) if len(idx) else np.nan,
                            alpha_upper=float(a[idx[-1]]) if len(idx) else np.nan,
                            branch_start_alpha=float(a[start]), secure_fraction=float(ok.mean())))
    pd.DataFrame(bnd).to_csv(os.path.join(OUT, 'bc_alpha_boundaries.csv'), index=False)

    # 5. ALLC-DISC edge at alpha = 0.8 (Table S5 analogue)
    edge = []
    seen = set()
    for norm, label, k1, k2, rule in C:
        if label == 'one_step' or (norm, k1, k2, rule) in seen:
            continue
        seen.add((norm, k1, k2, rule))
        rec = IR.Record(k1, k2, 0.8, 1.0, rule)
        res = IR.resident(norm, rec)
        o = IR.odisc(norm, rec, res=res)
        u = IR.unconditional(norm, rec, res=res)
        eqs, adv0 = IR.generous_edge_equilibrium(norm, rec)
        st = [e for e in eqs if e['edge_stable']]
        e0 = st[0] if st else dict(f_ALLC=np.nan, ALLD_growth=np.nan, rho_int=np.nan)
        edge.append(dict(norm=norm, architecture=label, k1=k1, k2=k2, rule=rule, alpha=0.8, M=o['M'], R_U=u['R_U'],
                         R_L=u['R_L'], f_ALLC=e0['f_ALLC'], rho_int=e0['rho_int'], ALLD_growth=e0['ALLD_growth'],
                         n_edge_equilibria=len(eqs)))
        print('edge', norm, label, rule, edge[-1], flush=True)
    pd.DataFrame(edge).to_csv(os.path.join(OUT, 'generous_edge.csv'), index=False)

    # 6. error-free threshold: H_min of the all-good resident (u_R = 1, DeltaPhi = 1) versus 1 - alpha
    delta = np.r_[np.geomspace(1e-7, 1e-2, 400), np.linspace(1e-2, 1, 20000)]
    ef = []
    for rule in ('reset', 'stepwise'):
        for k1 in range(1, 9):
            for k2 in range(0, 9):
                for a in np.linspace(0, 1, 21):
                    p = E.params('SJ', k1, k2, a, 1.0, rule=rule)
                    H = (1 - E.response(p, 1 - delta)) / delta
                    ef.append(dict(rule=rule, k1=k1, k2=k2, alpha=a, H_min=float(H.min()), one_minus_alpha=1 - a,
                                   gap=float((1 - a) - H.min()), delta_at_min=float(delta[H.argmin()])))
    ef = pd.DataFrame(ef)
    ef.to_csv(os.path.join(OUT, 'errorfree_threshold.csv'), index=False)
    print('error-free: max (1-alpha) - H_min by rule:', ef.groupby('rule').gap.max().to_dict())

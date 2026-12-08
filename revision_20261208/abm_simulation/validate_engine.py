"""
Checks of the agent-based model against the mean-field theory, before any
strategy dynamics.

Test 1 (record): a single inertial record fed i.i.d. assessments that are
positive with probability u must spend, on average, a fraction R(u) of time
regarded as good (Eq. 7). This is exact, so the simulated average must agree
with R(u) within its Monte Carlo error.

Test 2 (population, fixed composition): at fixed strategy frequencies the
simulated stationary reputations r_I and strategy payoffs Pi_I must approach
the mean-field values (Methods Eqs. 8 and 10, relaxed from all-good) as N
grows. The mean field neglects finite-N effects (a donor is never its own
recipient, an observer can coincide with the donor or the recipient,
correlations among records), all of which vanish as N -> infinity, so the
deviation should shrink with N, roughly as 1/N.

Usage: python validate_engine.py   (writes results/validation/*.csv)
"""

from pathlib import Path
import time

import numpy as np
import pandas as pd

import abm_engine as E

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "validation"

ARCHITECTURES = [("instantaneous", 0, 0, 1.0, 1.0), ("one_step", 1, 1, 1.0, 1.0),
                 ("SC_selected", 2, 0, 1.0, 1.0), ("SH_selected", 3, 0, 1.0, 1.0),
                 ("SJ_selected", 4, 3, 1.0, 1.0), ("SS_selected", 1, 2, 1.0, 1.0),
                 ("SJ_selected_alpha0.8", 4, 3, 0.8, 1.0), ("one_step_partial", 1, 1, 0.5, 0.5)]


def test_record(steps=4_000_000):
    rows = []
    for name, k1, k2, a, b in ARCHITECTURES:
        for u in (0.05, 0.3, 0.5, 0.7, 0.95, 0.99):
            sim = E.iid_record_average(k1, k2, a, b, u, steps=steps, seed=7)
            th = float(E.reputation_map(u, k1, k2, a, b))
            rows.append(dict(architecture=name, k1=k1, k2=k2, alpha=a, beta=b, u=u,
                             simulated=sim, theory=th, difference=sim - th))
    return pd.DataFrame(rows)


CONDITIONS = [("SC", 1, 1), ("SC", 2, 0), ("SH", 1, 1), ("SH", 3, 0), ("SJ", 1, 1), ("SJ", 4, 3)]
FREQS = [(1 / 3, 1 / 3, 1 / 3), (0.1, 0.1, 0.8), (0.2, 0.6, 0.2)]   # (ALLC, ALLD, DISC)


def counts(f, N):
    n_c, n_d = round(f[0] * N), round(f[1] * N)
    return (n_c, n_d, N - n_c - n_d)


def test_population(Ns=(100, 200, 400), replicates=2, burnin=100, sample=300):
    rows = []
    t0 = time.time()
    for norm, k1, k2 in CONDITIONS:
        for f in FREQS:
            for N in Ns:
                m = E.ReputationModel(norm, k1, k2, N=N)
                n = counts(f, N)
                # mean field at the simulated composition n/N; payoffs counted over
                # the other N-1 individuals, as in the simulation, so that any
                # remaining difference comes from the reputations themselves
                mf_pay, mf_r = E.meanfield_payoffs(n, m, finite_N=True)
                pays, reps = [], []
                for rep in range(replicates):
                    pay, r = m.simulate(n, replicate=rep, burnin_sweeps=burnin,
                                        sample_sweeps=sample)
                    pays.append(np.nanmean(pay, 0))
                    reps.append(np.nanmean(r, 0))
                pays, reps = np.array(pays), np.array(reps)
                for I, name in enumerate(E.STRATEGY_NAMES):
                    if n[I] == 0:
                        continue
                    rows.append(dict(norm=norm, k1=k1, k2=k2, f_ALLC=f[0], f_ALLD=f[1],
                                     f_DISC=f[2], N=N, strategy=name,
                                     r_sim=reps[:, I].mean(), r_mf=mf_r[I],
                                     pi_sim=pays[:, I].mean(), pi_mf=mf_pay[I],
                                     pi_sim_se=pays[:, I].std(ddof=1) / np.sqrt(replicates)))
                print(f"{norm} ({k1},{k2}) f={tuple(round(x, 2) for x in f)} N={N}: "
                      f"max|dr|={np.max(np.abs(reps.mean(0) - mf_r)):.4f} "
                      f"max|dPi|={np.max(np.abs(pays.mean(0) - mf_pay)):.4f} "
                      f"({time.time() - t0:.0f} s)", flush=True)
    df = pd.DataFrame(rows)
    df["dr"] = df.r_sim - df.r_mf
    df["dpi"] = df.pi_sim - df.pi_mf
    return df


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    rec = test_record()
    rec.to_csv(OUT / "record_iid_test.csv", index=False)
    print(rec.groupby("architecture")["difference"].agg(lambda x: np.max(np.abs(x))))
    pop = test_population()
    pop.to_csv(OUT / "fixed_composition_test.csv", index=False)

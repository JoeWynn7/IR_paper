"""Checks of the numbers drawn in Extended Data Fig. 1 (run from this folder: python verify_ed_fig1.py).

A  data/recognition_summary.csv is the mean of the 30 replicates in data/recognition_raw.csv (all 196 conditions).
B  The 12 conditions of panels a-d, all 30 replicates each, are simulated again with the verified simulator
   (recognition_sim.py, same seeds) and compared with recognition_raw.csv.
C  Independent simulator: abm_engine.ReputationModel (written separately for the evolutionary simulations,
   events of Supplementary Note 6) at equal strategy numbers, 10 replicates per condition, compared with the
   30-replicate means.
D  Independent mean-field solver written here (closed-form reputation map, assessment probabilities under the
   two mean-field assumptions of Methods, relaxation from all-good) compared with the verified engine (irsim)
   for all 196 conditions.
E  data/threshold_sensitivity.csv and data/selected_architectures.csv are recomputed from the summary with the
   selection rule (drift criterion, minimum K, then larger separation, smaller disagreement, k1, k2).
Writes verification_report.txt.
"""
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
DATA = ROOT / "data"
NORMS = ("SC", "SH", "SJ", "SS")
REPRESENTATIVE = {"SC": (2, 0), "SH": (3, 0), "SJ": (4, 3), "SS": (1, 2)}
KEY = [(n, k1, k2) for n in NORMS for (k1, k2) in [(0, 0), (1, 1), REPRESENTATIVE[n]]]
NORM_PQ = {"SC": (1., 0.), "SH": (0., 0.), "SJ": (0., 1.), "SS": (1., 1.)}   # P(positive | C to bad), P(positive | D to bad)
E1 = E2 = 0.02
LINES = []


def report(text=""):
    print(text, flush=True)
    LINES.append(text)


raw = pd.read_csv(DATA / "recognition_raw.csv")
summary = pd.read_csv(DATA / "recognition_summary.csv")
theory = pd.read_csv(DATA / "meanfield_reputations.csv") if (DATA / "meanfield_reputations.csv").is_file() else None
METRICS = ["g_DISC", "g_ALLC", "g_ALLD", "separation", "disagreement"]

# A ------------------------------------------------------------------------------------------
report("A. Summary = mean of the 30 replicates")
means = raw.groupby(["norm", "k1", "k2"])[METRICS].mean().reset_index()
counts = raw.groupby(["norm", "k1", "k2"]).size()
m = summary.merge(means, on=["norm", "k1", "k2"], suffixes=("", "_raw"))
diff = max(np.abs(m[c] - m[c + "_raw"]).max() for c in METRICS)
report(f"   conditions {len(m)}, replicates per condition {counts.min()}-{counts.max()}, "
       f"max |summary - mean(raw)| = {diff:.1e}")
sep = 0.5 * (raw.g_DISC + raw.g_ALLC) - raw.g_ALLD
report(f"   separation = (g_DISC + g_ALLC)/2 - g_ALLD in every replicate: max deviation {np.abs(sep - raw.separation).max():.1e}")
report(f"   all conditions pass the drift criterion: {bool(summary.convergence_flag.all())}")

# B ------------------------------------------------------------------------------------------
report("\nB. Panels a-d: 12 conditions x 30 replicates simulated again with the verified simulator")
import recognition_sim as RSIM
t0 = time.time()
rows = []
for norm, k1, k2 in KEY:
    for rep in range(30):
        rows.append(dict(norm=norm, k1=k1, k2=k2, replicate=rep, **RSIM.replicate(norm, k1, k2, rep)))
new = pd.DataFrame(rows)
mb = new.merge(raw, on=["norm", "k1", "k2", "replicate"], suffixes=("", "_saved"))
assert len(mb) == 360
same_seed = bool((mb.seed == mb.seed_saved).all())
dB = max(np.abs(mb[c] - mb[c + "_saved"]).max() for c in METRICS)
report(f"   360 replicates in {time.time() - t0:.0f} s; seeds identical: {same_seed}; "
       f"max |new - saved| over g, separation, disagreement = {dB:.1e}")

# C ------------------------------------------------------------------------------------------
report("\nC. Independent simulator (abm_engine.ReputationModel), N = 150, 10 replicates x 1000 sampled sweeps")
import abm_engine as E
rows = []
for norm, k1, k2 in KEY:
    model = E.ReputationModel(norm, k1, k2, 1.0, 1.0, N=150, e1=E1, e2=E2, burnin_sweeps=800, sample_sweeps=1000,
                              base_seed=20261210)
    g = np.mean([np.nanmean(model.simulate((50, 50, 50), replicate=r)[1], axis=0) for r in range(10)], axis=0)
    s = summary[(summary.norm == norm) & (summary.k1 == k1) & (summary.k2 == k2)].iloc[0]
    saved = np.array([s.g_ALLC, s.g_ALLD, s.g_DISC])
    rows.append(dict(norm=norm, k1=k1, k2=k2, g_ALLC=g[0], g_ALLD=g[1], g_DISC=g[2],
                     max_diff=float(np.abs(g - saved).max())))
C = pd.DataFrame(rows)
report(C.round(4).to_string(index=False))
report(f"   max |independent - saved| = {C.max_diff.max():.4f}")


# D ------------------------------------------------------------------------------------------
def reputation_map(u, k1, k2):
    """Fraction of time in good standing (alpha = beta = 1, direct reset). Good standing ends after k1 + 1
    consecutive negative assessments, bad standing after k2 + 1 consecutive positive ones; the expected waiting
    time for a run of n events of probability p is (1 - p^n) / ((1 - p) p^n)."""
    u = np.clip(u, 1e-300, 1 - 1e-16)
    v = 1 - u
    t_good = (1 - v ** (k1 + 1)) / (u * v ** (k1 + 1))
    t_bad = (1 - u ** (k2 + 1)) / (v * u ** (k2 + 1))
    return t_good / (t_good + t_bad)


def assessment_probabilities(r, f, norm):
    """u_I for (ALLC, ALLD, DISC): donor's and observer's images of the recipient independent given the
    recipient's strategy (assumption A1). Realized cooperation fails with e1; the assessment flips with e2."""
    p, q = NORM_PQ[norm]
    g1, g2 = (f * r).sum(), (f * r * r).sum()            # P(observer: good), P(donor and observer: good)
    flip = lambda x: x * (1 - E2) + (1 - x) * E2
    coop = lambda good: (1 - E1) * (1.0 if good else p) + E1 * (0.0 if good else q)   # intended cooperation
    defect = lambda good: 0.0 if good else q
    u_c = g1 * coop(True) + (1 - g1) * coop(False)
    u_d = g1 * defect(True) + (1 - g1) * defect(False)
    u_z = g2 * coop(True) + (g1 - g2) * coop(False) + (g1 - g2) * defect(True) + (1 - 2 * g1 + g2) * defect(False)
    return np.array([flip(u_c), flip(u_d), flip(u_z)])


def meanfield(norm, k1, k2, r0, f=np.full(3, 1 / 3), dt=0.05, tol=1e-12, max_steps=2_000_000):
    """Relaxation dr/dt = R(u(r)) - r from r0 by fourth-order Runge-Kutta (an Euler scheme can jump across a
    basin boundary near a separatrix, e.g. SJ (4,4) from all-bad)."""
    flow = lambda r: reputation_map(assessment_probabilities(r, f, norm), k1, k2) - r
    r = np.array(r0, float)
    for _ in range(max_steps):
        a = flow(r); b = flow(r + dt / 2 * a); c = flow(r + dt / 2 * b); d = flow(r + dt * c)
        step = (a + 2 * b + 2 * c + d) / 6
        r = r + dt * step
        if np.abs(step).max() < tol:
            return r
    raise RuntimeError("no convergence")


report("\nD. Independent mean-field solver vs verified engine (irsim), equal frequencies, all 196 conditions")
import irsim
rows = []
for _, s in summary.iterrows():
    norm, k1, k2 = s.norm, int(s.k1), int(s.k2)
    mine = meanfield(norm, k1, k2, np.ones(3))
    mine0 = meanfield(norm, k1, k2, np.zeros(3))
    p = irsim.params(norm, k1, k2, 1.0, 1.0, E1, E2, 5.0, 1.0)
    eng, _ = irsim.reputations(p, np.full((1, 3), 1 / 3))
    eng0, _ = irsim.reputations(p, np.full((1, 3), 1 / 3), r0=np.zeros((1, 3)))
    rows.append(dict(norm=norm, k1=k1, k2=k2, diff_all_good=float(np.abs(mine - eng[0]).max()),
                     diff_all_bad=float(np.abs(mine0 - eng0[0]).max())))
D = pd.DataFrame(rows)
report(f"   max |independent - irsim|: from all-good {D.diff_all_good.max():.1e}, from all-bad {D.diff_all_bad.max():.1e}")
if theory is not None:
    t = theory.merge(summary[["norm", "k1", "k2"]], on=["norm", "k1", "k2"])
    eng_cols = []
    for _, s in t.iterrows():
        eng_cols.append(meanfield(s.norm, int(s.k1), int(s.k2), np.ones(3)))
    eng_cols = np.array(eng_cols)
    dd = np.abs(eng_cols - t[["r_ALLC", "r_ALLD", "r_DISC"]].to_numpy()).max()
    report(f"   data/meanfield_reputations.csv (the bars of a-d) vs independent solver: max {dd:.1e}")

# E ------------------------------------------------------------------------------------------
report("\nE. Panels e-h: threshold sensitivity recomputed from the summary")


def choose(peers, smin, dmax, conservative=False):
    sep_col = "separation_lo" if conservative else "separation"
    dis_col = "disagreement_hi" if conservative else "disagreement"
    ok = peers[peers.convergence_flag & (peers[sep_col] >= smin) & (peers[dis_col] <= dmax)]
    if ok.empty:
        return None
    ok = ok.assign(K=ok.k1 + ok.k2, neg_sep=-ok.separation)
    return ok.sort_values(["K", "neg_sep", "disagreement", "k1", "k2"]).iloc[0]


sens = pd.read_csv(DATA / "threshold_sensitivity.csv")
bad = 0
for _, row in sens.iterrows():
    peers = summary[summary.norm == row.norm]
    c = choose(peers, row.separation_threshold, row.disagreement_threshold, row.selection == "pointwise_CI")
    expected = None if c is None else (int(c.k1), int(c.k2))
    saved = (int(row.k1), int(row.k2)) if bool(row.found) else None
    bad += expected != saved
report(f"   {len(sens)} cells (mean and interval rules): {len(sens) - bad} reproduced, {bad} differ")
sel = pd.read_csv(DATA / "selected_architectures.csv")
ok = all((int(r.k1), int(r.k2)) == REPRESENTATIVE[r.norm] ==
         tuple(int(v) for v in choose(summary[summary.norm == r.norm], .8, .1)[["k1", "k2"]]) for _, r in sel.iterrows())
report(f"   default criteria select SC (2,0), SH (3,0), SJ (4,3), SS (1,2): {ok}")

(ROOT / "verification_report.txt").write_text("\n".join(LINES) + "\n")

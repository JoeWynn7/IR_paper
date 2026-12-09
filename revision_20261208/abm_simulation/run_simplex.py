"""
Agent-based counterparts of Fig. 3b-c: strategy trajectories on the simplex in a
finite population with simulated private reputations, one condition per call.

    python run_simplex.py basins                        # engine basins (once, ~2 min)
    python run_simplex.py starts                        # representative starting points (once)
    python run_simplex.py run --norm SJ --k1 4 --k2 3   # simulate one condition
    python run_simplex.py figure                        # draw all finished conditions

Reputation layer (abm_engine.ReputationModel): at each composition, reputations
are simulated from all-good with the event rules of Supplementary Note 6 and the
strategy-mean expected payoffs (per interaction) are cached.

Strategy layer: pairwise imitation with the Fermi rule, as in Kawakatsu et al.
(PNAS 2024; code github.com/tkessinger/NeutralGossip, where payoffs are divided
by N and beta = 1). A learner imitates a role model with probability
1 / (1 + exp[-beta (pi_model - pi_learner)]) with per-interaction payoffs and
beta = BETA (default 10; Kawakatsu's value 1 gives paths dominated by drift at
N = 100). No mutation.

Stopping rule: a run stops as soon as one strategy is extinct (or at fixation).
The population is then confined to an edge for ever (no mutation), and the
remaining one-dimensional dynamics are continued with the deterministic
replicator flow of the verified engine from the landing point (dashed in the
figure). Selection along two edges is far weaker than a population of 100 and
the sampling noise of the simulated payoffs (~1e-3) can resolve: on the
ALLC-DISC edge Pi_DISC - Pi_ALLC is at most 3.6e-3 under one-step inertia and
4e-7 to 6e-5 under the selected depth pairs (except SS), and on the
low-reputation part of the ALLD-DISC edge DISC earns only slightly less than
ALLD (VERIFICATION_REPORT section 4.1). Left to the simulation, runs there end
by drift, e.g. at ALLC or, for one-step SH, at DISC.

Basins (shading) and equilibria come from the verified analysis: the cooperative
basin is computed with verified/engine (attractor-based definition, final
cooperation >= 0.01; VERIFICATION_REPORT section 4), the equilibria from
verified/figure3_ed2-ed5_ed9/data/simplex_dynamics/equilibria.csv.
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

import abm_engine as E
import run_condition as RC

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "simplex"
VAL = HERE / "results" / "validation"
ENGINE = HERE.parents[1] / "verified" / "engine"
NAMES = {"SC": "Scoring", "SH": "Shunning", "SJ": "Stern judging", "SS": "Simple standing"}
NORMS = ("SC", "SH", "SJ", "SS")
N_POP = 100
BETA = 10.0
E1 = 0.02
COOP_CUT = 0.01 / (1 - E1)          # on intended cooperation (realized >= 0.01)
BASINS = VAL / "engine_basins_M60.npz"
STARTS = VAL / "initial_points_representative.json"


def _irsim():
    sys.path.insert(0, str(ENGINE))
    import irsim
    return irsim


def regime(k1, k2, norm):
    return "one_step" if (k1, k2) == (1, 1) else "multi_step"


# ----------------------------------------------------------------------------
# Replicator basins with the verified engine
# ----------------------------------------------------------------------------
def lattice(M=60):
    return np.array([(i / M, j / M, (M - i - j) / M) for i in range(M + 1) for j in range(M + 1 - i)])


def compute_basins(M=60):
    irsim = _irsim()
    lat = lattice(M)
    out = {}
    for norm in NORMS:
        for k1, k2 in [(1, 1), RC.SELECTED[norm]]:
            res, _ = irsim.run(irsim.params(norm, k1, k2, 1.0, 1.0), lat)
            out[f"{regime(k1, k2, norm)}_{norm}"] = res[0]
    VAL.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(BASINS, lattice=lat, **out)


def replicator_outcome(norm, k1, k2, f0):
    """Outcome of the replicator trajectory from f0 (verified engine)."""
    irsim = _irsim()
    res, _ = irsim.run(irsim.params(norm, k1, k2, 1.0, 1.0), np.atleast_2d(f0))
    return np.where(res[0][:, 6] >= COOP_CUT, "cooperative", "defective"), res[0]


# ----------------------------------------------------------------------------
# Representative starting points
# ----------------------------------------------------------------------------
def _kmeans(P, k, iters=200):
    C = [P[np.argmin(np.linalg.norm(P - P.mean(0), axis=1))]]
    while len(C) < k:
        d = np.min([np.linalg.norm(P - c, axis=1) for c in C], axis=0)
        C.append(P[np.argmax(d)])
    C = np.array(C)
    for _ in range(iters):
        lab = np.argmin(((P[:, None, :] - C[None]) ** 2).sum(-1), 1)
        C = np.array([P[lab == j].mean(0) if np.any(lab == j) else C[j] for j in range(k)])
    return C


def choose_starts(norm, total=9, margin=0.06, edge_min=0.05, min_sep=0.06):
    """Starting points that represent every outcome class of the two depth pairs.

    Classes (engine basins of (1,1) and of the selected pair): cooperative under
    both, cooperative only under the selected pair, defective under both
    (cooperative only under (1,1) does not occur at the reference parameters).
    Slots are allocated in proportion to class area (at least one for a class
    covering >= 3% of the simplex, two for >= 10%). Candidates are lattice
    points whose neighbours within `margin` share their class and whose
    frequencies are all >= `edge_min`; the starts are the candidates closest to
    the k-means centres of each class. Classes that are thin strips along an
    edge (one-step SH, the defective strip of SC) are searched again with
    smaller margins if they cover >= 8% of the simplex; smaller classes without
    a candidate at the full margin get no start.
    """
    d = np.load(BASINS)
    lat = d["lattice"]
    a = d[f"one_step_{norm}"][:, 6] >= COOP_CUT
    s = d[f"multi_step_{norm}"][:, 6] >= COOP_CUT
    lab = np.where(a & s, "cooperative under both",
                   np.where(~a & s, "cooperative only under the selected pair",
                            np.where(a & ~s, "cooperative only under (1,1)", "defective under both")))
    D = np.linalg.norm(lat[:, None, :] - lat[None, :, :], axis=2)
    kinds, area = np.unique(lab, return_counts=True)
    area = area / area.sum()
    out = []
    for k, ar in zip(kinds, area):
        n = max(1 if ar >= 0.03 else 0, int(round(total * ar)))
        if ar >= 0.10:
            n = max(n, 2)
        tries = [(margin, edge_min)] + ([(0.05, 0.03), (0.04, 0.02), (0.03, 0.017)] if ar >= 0.08 else [])
        for mg, em in tries:
            ok = np.array([np.all(lab[D[i] <= mg] == lab[i]) for i in range(len(lat))]) & (lat.min(1) >= em - 1e-9)
            cand = lat[(lab == k) & ok]
            if len(cand):
                break
        if n == 0 or not len(cand):
            continue
        for c in _kmeans(cand, min(n, len(cand))):
            q = cand[np.argmin(np.linalg.norm(cand - c, axis=1))]
            if all(np.linalg.norm(q - np.array([t["f_ALLC"], t["f_ALLD"], t["f_DISC"]])) > min_sep for t in out):
                out.append(dict(f_ALLC=round(float(q[0]), 4), f_ALLD=round(float(q[1]), 4),
                                f_DISC=round(float(q[2]), 4), kind=str(k)))
    return out


# ----------------------------------------------------------------------------
# Stochastic runs
# ----------------------------------------------------------------------------
def folder(norm, k1, k2, N=N_POP):
    d = OUT / f"{norm}_k1-{k1}_k2-{k2}_N-{N}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def run(norm, k1, k2, starts, replicates=3, N=N_POP, beta=BETA, max_updates=2_000_000,
        burnin_sweeps=100, sample_sweeps=300, base_seed=20261209):
    model = E.ReputationModel(norm, k1, k2, 1.0, 1.0, N=N, burnin_sweeps=burnin_sweeps,
                              sample_sweeps=sample_sweeps, base_seed=20261208)
    out = folder(norm, k1, k2, N)
    rows, summ = [], []
    t0 = time.time()
    for a, s in enumerate(starts, 1):
        n0 = RC.counts_from_cdz((s["f_ALLC"], s["f_ALLD"], s["f_DISC"]), N)
        for r in range(replicates):
            path, why = E.evolve(model, n0, omega=beta, rule="fermi", stop_when_alld_extinct=False,
                                 stop_at_edge=True, max_updates=max_updates, seed=base_seed + 1000 * a + r)
            rows += [(a, r, t, nc, nd, nz) for t, nc, nd, nz in path]
            end = path[-1, 1:]
            summ.append(dict(init=a, replicate=r, kind=s["kind"], start_ALLC=n0[0], start_ALLD=n0[1],
                             start_DISC=n0[2], end_ALLC=end[0], end_ALLD=end[1], end_DISC=end[2],
                             updates=int(path[-1, 0]), stop=why))
            print(f"[{norm} ({k1},{k2})] init {a} rep {r}: {tuple(int(x) for x in n0)} -> "
                  f"{tuple(int(x) for x in end)} ({why}, {path[-1, 0]} updates; {time.time() - t0:.0f} s, "
                  f"{len(model.cache)} compositions)", flush=True)
    pd.DataFrame(rows, columns=["init", "replicate", "update", "n_ALLC", "n_ALLD", "n_DISC"]).to_csv(
        out / "trajectories.csv", index=False)
    summ = pd.DataFrame(summ)
    S = summ[["start_ALLC", "start_ALLD", "start_DISC"]].to_numpy(float) / N
    summ["replicator"] = replicator_outcome(norm, k1, k2, S)[0]
    L = summ[["end_ALLC", "end_ALLD", "end_DISC"]].to_numpy(float) / N
    cont, fin = replicator_outcome(norm, k1, k2, L)          # deterministic continuation on the edge
    summ["final_ALLC"], summ["final_ALLD"], summ["final_DISC"] = fin[:, 0], fin[:, 1], fin[:, 2]
    summ["final_intended_cooperation"] = fin[:, 6]
    summ["simulated"] = cont
    summ["agree"] = summ["simulated"] == summ["replicator"]
    summ.to_csv(out / "trajectory_summary.csv", index=False)
    RC.save_cache(model, out)
    cfg = dict(norm=norm, k1=k1, k2=k2, alpha=1.0, beta_readout=1.0, N=N, e1=E1, e2=0.02, b=5.0, c=1.0,
               update_rule="pairwise imitation, Fermi rule on per-interaction payoffs",
               selection_strength=beta, stop="first extinction (edge reached) or fixation; edge continued by the deterministic replicator flow", replicates=replicates,
               max_updates=max_updates, burnin_sweeps=burnin_sweeps, sample_sweeps=sample_sweeps,
               base_seed=base_seed, starts=starts)
    (out / "config.json").write_text(json.dumps(cfg, indent=1))
    return summ


# ----------------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------------
ROW = {"one_step": dict(col="#0077BB", shade="#d6e6f2"), "multi_step": dict(col="#D55E00", shade="#f8dfcf")}
GREY = "#7a7a7a"
H = np.sqrt(3) / 2


def xy(f):
    f = np.atleast_2d(f)
    return f[:, 0] + 0.5 * f[:, 2], H * f[:, 2]


def pct(v):
    return ">99.99%" if v > 0.9999 else f"{100 * v:.2f}%"


def draw_panel(ax, norm, k1, k2, N=N_POP):
    import matplotlib.tri as mtri
    from matplotlib.patches import Circle
    reg = regime(k1, k2, norm)
    col = ROW[reg]["col"]
    d = np.load(BASINS)
    X, Y = xy(d["lattice"])
    coop = (d[f"{reg}_{norm}"][:, 6] >= COOP_CUT).astype(float)
    ax.tricontourf(mtri.Triangulation(X, Y), coop, levels=[0.5, 1.5], colors=[ROW[reg]["shade"]], zorder=0)
    ax.plot([0, 1, .5, 0], [0, 0, H, 0], color="#2F2F2F", lw=.75, zorder=6)
    ax.text(0, -.05, "ALLD", ha="center", va="top")
    ax.text(1, -.05, "ALLC", ha="center", va="top")
    ax.text(.5, H + .04, "DISC", ha="center", va="bottom")
    fd = folder(norm, k1, k2, N)
    traj = pd.read_csv(fd / "trajectories.csv")
    summ = pd.read_csv(fd / "trajectory_summary.csv").set_index(["init", "replicate"])
    for (a, r), g in traj.groupby(["init", "replicate"]):
        coop_run = summ.loc[(a, r), "simulated"] == "cooperative"
        x, y = xy(g[["n_ALLC", "n_ALLD", "n_DISC"]].to_numpy() / N)
        ax.plot(x, y, color=col if coop_run else GREY, lw=.8, alpha=.85, zorder=3, solid_joinstyle="round")
        e0 = g[["n_ALLC", "n_ALLD", "n_DISC"]].to_numpy()[-1] / N
        e1_ = summ.loc[(a, r), ["final_ALLC", "final_ALLD", "final_DISC"]].to_numpy(float)
        if np.abs(e1_ - e0).max() > 1e-3:
            xe, ye = xy(np.array([e0, e1_]))
            ax.plot(xe, ye, color=col if coop_run else GREY, lw=1.1, ls=(0, (2, 1.5)), zorder=6.5)
    for _, s in summ.reset_index().drop_duplicates("init").iterrows():
        x, y = xy(np.array([s["start_ALLC"], s["start_ALLD"], s["start_DISC"]]) / N)
        ax.plot(x, y, marker="x", ms=4.5, mew=1.1, color="k", zorder=7, ls="")
    eq = pd.read_csv(RC.MF_DIR / "equilibria.csv")
    eq = eq[eq["case"] == f"{reg}_{norm}"]
    for _, e in eq.iterrows():
        p0 = xy([e["f_ALLC"], e["f_ALLD"], e["f_DISC"]])
        ax.add_patch(Circle((p0[0][0], p0[1][0]), radius=.022, facecolor=col if e["marker_filled"] else "white",
                            edgecolor=col, lw=.9, zorder=8, clip_on=False))
    # flow reversals at a jump of the all-good reputation branch on the ALLD-DISC edge (not roots, so
    # absent from equilibria.csv; they bound the cooperative basin and act as unstable points of the edge flow)
    rv = pd.read_csv(VAL / "alld_disc_edge_reversals.csv")
    for _, e in rv[(rv["case"] == f"{reg}_{norm}") & (rv["type"] == "jump")].iterrows():
        p0 = xy([e["f_ALLC"], e["f_ALLD"], e["f_DISC"]])
        ax.add_patch(Circle((p0[0][0], p0[1][0]), radius=.022, facecolor="white", edgecolor=col, lw=.9,
                            zorder=8, clip_on=False))
    # cooperative stable equilibrium: label its intended cooperation (as in Fig. 3)
    # label: intended cooperation simulated with private reputations at that state (N = 100;
    # results/validation/simulated_intended_cooperation.csv), not the mean-field value
    sim = pd.read_csv(VAL / "simulated_intended_cooperation.csv")
    st = eq[(eq["marker_filled"]) & (eq["intended_cooperation"] > 0.5)]
    for _, e in st.iterrows():
        p0 = np.array([v[0] for v in xy([e["f_ALLC"], e["f_ALLD"], e["f_DISC"]])])
        row = sim[(sim["case"] == f"{reg}_{norm}") & (sim["n_ALLC"] == round(e["f_ALLC"] * N))]
        ax.annotate(pct(float(row["simulated_intended_mean"].iloc[0])), xy=p0 + np.array([.03, .0]), xytext=p0 + np.array([.2, -.06]),
                    color=col, fontsize=7, ha="left", va="center", zorder=9,
                    arrowprops=dict(arrowstyle="->", color=col, lw=.8, shrinkA=0, shrinkB=1))
    ax.set_xlim(-.14, 1.14)
    ax.set_ylim(-.12, H + .12)
    ax.set_aspect("equal")
    ax.axis("off")


def figure_all(path=None):
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    fig, axes = plt.subplots(2, 4, figsize=(7.2, 4.3))
    for c, norm in enumerate(NORMS):
        for r, (k1, k2) in enumerate([(1, 1), RC.SELECTED[norm]]):
            ax = axes[r, c]
            if (folder(norm, k1, k2) / "trajectory_summary.csv").exists():
                draw_panel(ax, norm, k1, k2)
            else:
                ax.axis("off")
            if r == 0:
                ax.set_title(NAMES[norm], fontsize=8, pad=10, loc="center")
            else:
                ax.text(.5, -.2, f"$(k_1,k_2)=({k1},{k2})$", transform=ax.transAxes, ha="center", fontsize=7)
    for r, (lab, reg) in enumerate([("Symmetric inertia", "one_step"), ("Asymmetric inertia", "multi_step")]):
        axes[r, 0].text(-.12, .5, lab, rotation=90, transform=axes[r, 0].transAxes, ha="center", va="center",
                        fontsize=8, color=ROW[reg]["col"])
        axes[r, 0].text(-.2, 1.05, "ab"[r], transform=axes[r, 0].transAxes, fontweight="bold", fontsize=10)
    handles = [Patch(facecolor=ROW["one_step"]["shade"], label="Cooperative basin (replicator dynamics)"),
               Line2D([], [], color=ROW["one_step"]["col"], lw=1.2, label="Simulation, cooperative outcome (row colour)"),
               Line2D([], [], color=ROW["one_step"]["col"], lw=1.2, ls=(0, (2, 1.5)),
                      label="Deterministic flow along the edge reached"),
               Line2D([], [], color=GREY, lw=1.2, label="Simulation, defective outcome"),
               Line2D([], [], ls="", marker="x", color="k", label="Initial composition"),
               Line2D([], [], ls="", marker="o", mfc="k", mec="k", label="Stable equilibrium"),
               Line2D([], [], ls="", marker="o", mfc="white", mec="k", label="Unstable equilibrium")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=6.5, bbox_to_anchor=(.5, -.03))
    fig.subplots_adjust(left=.05, right=.99, top=.93, bottom=.16, wspace=.12, hspace=.22)
    if path:
        fig.savefig(path, bbox_inches="tight")
    return fig


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["basins", "starts", "run", "figure"])
    ap.add_argument("--norm", choices=NORMS)
    ap.add_argument("--k1", type=int)
    ap.add_argument("--k2", type=int)
    ap.add_argument("--replicates", type=int, default=3)
    ap.add_argument("--beta", type=float, default=BETA)
    a = ap.parse_args()
    if a.what == "basins":
        compute_basins()
    elif a.what == "starts":
        STARTS.write_text(json.dumps({n: choose_starts(n) for n in NORMS}, indent=1))
    elif a.what == "run":
        run(a.norm, a.k1, a.k2, json.loads(STARTS.read_text())[a.norm], replicates=a.replicates, beta=a.beta)
    else:
        import matplotlib
        matplotlib.use("Agg")
        figure_all(OUT / "figure_simplex.pdf")


if __name__ == "__main__":
    main()

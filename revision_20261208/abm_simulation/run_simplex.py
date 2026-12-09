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
ENGINE = RC.ENGINE                                  # folder of irsim.py (see run_condition._first_dir)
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
    res, _ = irsim.run(irsim.params(norm, k1, k2, 1.0, 1.0), np.atleast_2d(f0), dt=0.05)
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
ROW = {"one_step": dict(col="#0077BB", shade="#D6E6F2"), "multi_step": dict(col="#D55E00", shade="#F8DFCF")}
GREY = "#7a7a7a"
H = np.sqrt(3) / 2
FIG3 = RC.FIG3                                      # basins and edge reversals of the Fig. 3 notebook
MM = 1 / 25.4
PANEL = (68 * MM, 64 * MM)                          # panel size of Fig. 3
STYLE = {'font.family': 'sans-serif', 'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
         'mathtext.fontset': 'custom', 'mathtext.rm': 'Arial', 'mathtext.it': 'Arial:italic',
         'mathtext.bf': 'Arial:bold', 'font.size': 7.5, 'axes.titlesize': 8.0, 'legend.fontsize': 7.0,
         'lines.linewidth': 0.6, 'axes.linewidth': 0.6, 'savefig.dpi': 600,
         'pdf.fonttype': 42, 'ps.fonttype': 42, 'svg.fonttype': 'none'}


def xy(f):
    f = np.atleast_2d(f)
    return f[:, 0] + 0.5 * f[:, 2], H * f[:, 2]


def pct(v):
    return ">99.99%" if v > 0.9999 else f"{100 * v:.2f}%"


def simulate_intended(norm, k1, k2, f_allc=0.0, N=N_POP, replicates=10, burnin_sweeps=300, sample_sweeps=1000,
                      base_seed=20261208):
    """Intended cooperation at an ALLC-DISC composition, from the agent-based reputation layer.

    Each replicate simulates the private records of N individuals from all-good (Supplementary Note 6
    events), discards burnin_sweeps and averages over sample_sweeps. Two read-outs per sweep:
      from payoffs: the population mean payoff is (b - c) times the mean help rate, and the help rate is
                    (1 - e1) times intended cooperation, so I = mean payoff / ((b - c)(1 - e1));
      from images:  I = x_ALLC + x_DISC * (mean over DISC observers o and targets j of the image of j
                    held by o), with o = j included (Supplementary Note 6.2).
    Returns a DataFrame with one row per replicate.
    """
    n = np.array([round(f_allc * N), 0, 0]); n[2] = N - n[0]
    m = E.ReputationModel(norm, k1, k2, 1.0, 1.0, N=N, burnin_sweeps=burnin_sweeps, sample_sweeps=sample_sweeps,
                          base_seed=base_seed)
    x = n / N
    rows = []
    for r in range(replicates):
        pay, rep = m.simulate(tuple(n), replicate=r)
        pbar = np.nansum(np.where(x > 0, x * pay, 0.0), axis=1)
        img = np.nansum(np.where(x > 0, x * rep, 0.0), axis=1)            # mean image over targets
        rows.append(dict(replicate=r, n_ALLC=int(n[0]), n_DISC=int(n[2]),
                         intended_from_payoffs=float(np.mean(pbar) / ((m.b - m.c) * (1 - m.e1))),
                         intended_from_images=float(x[0] + x[2] * np.mean(img))))
    return pd.DataFrame(rows)


def _basin_layer(ax, case, color):
    """Cooperative basin as in Fig. 3 (lattice classes refined at the boundary; figure3/basin_shading.py)."""
    import sys
    sys.path.insert(0, str(FIG3))
    import basin_shading as BS
    with np.load(FIG3 / "data" / "basins" / f"{case}.npz") as s:
        lat, fin = s["lattice"], s["final"]
    M = int(round(1 / np.diff(np.unique(lat[:, 0]))[0]))
    c = fin[:, 6] * (1 - E1) >= 0.01
    edge = lat.min(1) < 1e-12
    c[edge] = c[~edge][np.argmin(((lat[edge][:, None, :] - lat[~edge][None]) ** 2).sum(-1), axis=1)]
    ref = FIG3 / "data" / "basins_refined" / f"{case}.npz"
    if ref.is_file():
        with np.load(ref) as r:
            BS.draw_basin(ax, lat, c, M, r["edges"], r["points"], color, zorder=0)
    else:                                            # Fig. 3 notebook not run with refinement yet
        import matplotlib.tri as mtri
        X, Y = xy(lat)
        ax.tricontourf(mtri.Triangulation(X, Y), c.astype(float), levels=[.5, 1.5], colors=[color], zorder=0)


def draw_panel(ax, norm, k1, k2, N=N_POP, labels=None):
    """One simplex: Fig. 3 basin, simulated runs (stopped when the first strategy goes extinct; coloured by
    the outcome after the deterministic edge dynamics), starts, equilibria. labels: optional dict
    {f_ALLC of the stable cooperative state: intended cooperation} printed at that state."""
    from matplotlib.patches import Circle
    reg = regime(k1, k2, norm)
    case = f"{reg}_{norm}"
    col = ROW[reg]["col"]
    _basin_layer(ax, case, ROW[reg]["shade"])
    fd = folder(norm, k1, k2, N)
    traj = pd.read_csv(fd / "trajectories.csv")
    summ = pd.read_csv(fd / "trajectory_summary.csv").set_index(["init", "replicate"])
    for (a, r), g in traj.groupby(["init", "replicate"]):
        coop_run = summ.loc[(a, r), "simulated"] == "cooperative"
        x, y = xy(g[["n_ALLC", "n_ALLD", "n_DISC"]].to_numpy() / N)
        ax.plot(x, y, color=col if coop_run else GREY, lw=.8, alpha=.85, zorder=3, solid_joinstyle="round")
    for _, s in summ.reset_index().drop_duplicates("init").iterrows():
        x, y = xy(np.array([s["start_ALLC"], s["start_ALLD"], s["start_DISC"]]) / N)
        ax.plot(x, y, marker="x", ms=4.0, mew=1.0, color="k", zorder=7, ls="")
    # frame above every run, so runs that end on an edge all end under the black line
    ax.plot([0, 1, .5, 0], [0, 0, H, 0], color="#2F2F2F", lw=.75, zorder=6, solid_capstyle="round")
    ax.text(.08, -.08, "ALLD", ha="right", va="top", fontsize=7.5, color="#111111")
    ax.text(.92, -.08, "ALLC", ha="left", va="top", fontsize=7.5, color="#111111")
    ax.text(.5, H + .045, "DISC", ha="center", va="bottom", fontsize=7.5, color="#111111")
    eq = pd.read_csv(RC.MF_DIR / "equilibria.csv")
    eq = eq[eq["case"] == case]
    rv = pd.read_csv(FIG3 / "data" / "edge_reversals.csv")
    rv = rv[rv["case"] == case].assign(marker_filled=lambda d: ~d["repelling"])
    for _, e in pd.concat([eq[["f_ALLC", "f_ALLD", "f_DISC", "marker_filled"]],
                           rv[["f_ALLC", "f_ALLD", "f_DISC", "marker_filled"]]]).iterrows():
        p0 = xy([e["f_ALLC"], e["f_ALLD"], e["f_DISC"]])
        ax.add_patch(Circle((p0[0][0], p0[1][0]), radius=.019, facecolor=col if e["marker_filled"] else "white",
                            edgecolor=col, lw=.9, zorder=8, clip_on=False))
    if labels:
        for f_allc, value in labels.items():
            e = eq[(eq["marker_filled"]) & (np.abs(eq["f_ALLC"] - f_allc) < 0.02) & (eq["f_ALLD"] < 1e-9)].iloc[0]
            p0 = np.array([v[0] for v in xy([e["f_ALLC"], e["f_ALLD"], e["f_DISC"]])])
            ax.annotate(pct(value), xy=p0 + np.array([.03, 0.]), xytext=p0 + np.array([.2, -.06]), color=col,
                        fontsize=7, ha="left", va="center", zorder=9,
                        arrowprops=dict(arrowstyle="->", color=col, lw=.8, shrinkA=0, shrinkB=1))
    ax.set(xlim=(-.18, 1.18), ylim=(-.12, H + .14), aspect="equal")
    ax.axis("off")


def figure_all(path=None, labels=None):
    """2 x 4 figure (rows: (1,1), selected depths; columns SC, SH, SJ, SS) with Fig. 3 panel size and fonts.
    labels: optional {case: {f_ALLC: intended cooperation}}."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    plt.rcParams.update(STYLE)
    fig, axes = plt.subplots(2, 4, figsize=(4 * PANEL[0], 2 * PANEL[1] + 12 * MM))
    for c, norm in enumerate(NORMS):
        for r, (k1, k2) in enumerate([(1, 1), RC.SELECTED[norm]]):
            ax = axes[r, c]
            if (folder(norm, k1, k2) / "trajectory_summary.csv").exists():
                draw_panel(ax, norm, k1, k2, labels=(labels or {}).get(f"{regime(k1, k2, norm)}_{norm}"))
            else:
                ax.axis("off")
            if r == 0:
                ax.set_title(NAMES[norm].replace("judging", "Judging").replace("standing", "Standing"),
                             fontsize=8, pad=6)
            else:
                ax.text(.5, -.04, f"$(k_1,k_2)=({k1},{k2})$", transform=ax.transAxes, ha="center", va="top",
                        fontsize=7.5)
    for r, lab in enumerate(["Full one-step inertia", "Selected multi-step inertia"]):
        axes[r, 0].text(-.08, .5, lab, rotation=90, transform=axes[r, 0].transAxes, ha="center", va="center",
                        fontsize=8)
    handles = [Patch(facecolor=ROW["one_step"]["shade"], label="Cooperative basin (replicator dynamics)"),
               Line2D([], [], color=ROW["one_step"]["col"], lw=1.2, label="Simulation, cooperative outcome"),
               Line2D([], [], color=GREY, lw=1.2, label="Simulation, defective outcome"),
               Line2D([], [], ls="", marker="x", color="k", label="Initial composition"),
               Line2D([], [], ls="", marker="o", mfc="k", mec="k", label="Stable equilibrium"),
               Line2D([], [], ls="", marker="o", mfc="white", mec="k", label="Unstable equilibrium")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(.5, 0.0))
    fig.subplots_adjust(left=.04, right=.995, top=.95, bottom=.12, wspace=.02, hspace=.1)
    if path:
        fig.savefig(path, bbox_inches="tight", pad_inches=.08, facecolor="white")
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

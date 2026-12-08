"""
Agent-based counterparts of Fig. 3b-c: strategy trajectories on the simplex in a
finite population with simulated private reputations, one condition per call.

    python run_simplex.py --norm SJ --k1 4 --k2 3      # simulate one condition
    python run_simplex.py --figure                     # draw all finished conditions

Model (see README.md): at each composition, reputations are simulated from
all-good with the event rules of Supplementary Note 6 and the strategy-mean
expected payoffs are cached (abm_engine.ReputationModel). Strategies change by
pairwise comparison: a learner imitates a role model with probability
1/(1 + exp[-beta (P_model - P_learner)]), where P is the payoff accumulated over
the N-1 interactions with all other individuals and beta = 1, as in
Kawakatsu et al. (PNAS 2024). No mutation; each run goes to fixation or to
`max_updates`.

Selection is strong in this convention (beta times the per-interaction payoff
difference is about N-1 = 99 times larger than with averaged payoffs). The
deterministic limit of the process is then
    dx_i/dt = x_i sum_j x_j tanh(beta (N-1) (Pi_i - Pi_j) / 2),
which has the same rest points as the replicator equation of the main text but
moves along different paths, so its basin boundaries are not identical.
`basin_map` therefore classifies each point of the verified Fig. 3 grid under both
flows, and the starting points are taken only where both flows, under both
depth pairs, agree on the outcome with margin.
"""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

import abm_engine as E
import run_condition as RC

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "simplex"
VAL = HERE / "results" / "validation"
NAMES = {"SC": "Scoring", "SH": "Shunning", "SJ": "Stern judging", "SS": "Simple standing"}
N_POP = 100
BETA_TOTAL = 1.0                       # on payoffs accumulated over N-1 partners
E1, B, C = 0.02, 5.0, 1.0


# ----------------------------------------------------------------------------
# Deterministic flows on the verified Fig. 3 grid
# ----------------------------------------------------------------------------
def grid_payoffs(case):
    """Infinite-population payoffs (Methods) from the verified stationary reputations."""
    d = np.load(RC.MF_DIR / f"{case}.npz")
    f, r = d["frequencies"], d["reputations"]          # columns ALLC, ALLD, DISC
    xC, xD, xZ = f.T
    rC, rD, rZ = r.T
    help_disc = (1 - E1) * (f * r).sum(1)
    pi = np.column_stack([B * (1 - E1) * (xC + xZ * rC) - C * (1 - E1),
                          B * (1 - E1) * (xC + xZ * rD),
                          B * (1 - E1) * (xC + xZ * rZ) - C * help_disc])
    ok = np.isfinite(pi).all(1)
    return f[ok], pi[ok], d["rhs"][ok]


def _flows(case, beta_avg):
    from scipy.interpolate import LinearNDInterpolator
    from scipy.spatial import cKDTree
    f, pi, _ = grid_payoffs(case)
    ip = LinearNDInterpolator(f[:, [0, 2]], pi)
    tree = cKDTree(f[:, [0, 2]])

    def payoff(X):
        p = ip(X[:, [0, 2]])
        bad = ~np.isfinite(p).all(1)
        if bad.any():
            p[bad] = pi[tree.query(X[bad][:, [0, 2]])[1]]
        return p

    def replicator(X):
        p = payoff(X)
        return X * (p - (X * p).sum(1, keepdims=True))

    def pairwise(X):
        p = payoff(X)
        T = np.tanh(beta_avg * (p[:, :, None] - p[:, None, :]) / 2)
        return X * np.einsum("nij,nj->ni", T, X)
    return f, replicator, pairwise


def _rk4(F, X, dt, steps, keep=None):
    path = [X.copy()] if keep is not None else None
    for s in range(steps):
        k1 = F(X); k2 = F(X + dt / 2 * k1); k3 = F(X + dt / 2 * k2); k4 = F(X + dt * k3)
        X = np.clip(X + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4), 0, 1)
        X /= X.sum(1, keepdims=True)
        if keep is not None and (s + 1) % keep == 0:
            path.append(X.copy())
    return X if keep is None else np.array(path)


def classify(f_alld):
    """Cooperative: ALLD goes extinct (population ends on the ALLC-DISC edge)."""
    return np.where(np.asarray(f_alld) < 0.01, "cooperative", "defective")


def basin_map(case, N=N_POP, beta_total=BETA_TOTAL):
    """End state of every grid point under the replicator flow and the pairwise flow."""
    path = VAL / f"basins_{case}.npz"
    if path.exists():
        d = np.load(path)
        return d["f"], d["end_replicator"], d["end_pairwise"]
    f, rep, pw = _flows(case, beta_total * (N - 1))
    end_r = _rk4(rep, f.copy(), 0.5, 4000)          # t = 2000
    end_p = _rk4(pw, f.copy(), 0.05, 4000)          # t = 200 (rates up to ~N-1 times larger)
    VAL.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, f=f, end_replicator=end_r, end_pairwise=end_p)
    return f, end_r, end_p


def choose_starts_8(norm, total=8, n_each=(3, 3, 2), step=0.025, margins=(0.05, 0.03)):
    """Eight starting points for one norm: `n_each` per group where the group exists.

    Each group is searched at margin 0.05 and, if empty, at 0.03; the slots of a
    group that is still empty go to the other groups (the middle group first).
    """
    pools = []
    for g in range(3):
        got = []
        for mg in margins:
            got = [s for s in choose_starts(norm, margin=mg, n_each=(50, 50, 50), step=step)
                   if s["kind"] == list(GROUPS)[g]]
            if got:
                break
        pools.append(got)
    want = list(n_each)
    while sum(w for w, p in zip(want, pools) if p) < total and any(pools):
        for g in (1, 0, 2):
            if pools[g] and sum(w for w, p in zip(want, pools) if p) < total:
                want[g] += 1
    out = []
    for g, pool in enumerate(pools):
        if not pool:
            continue
        P = np.array([[s["f_ALLC"], s["f_ALLD"], s["f_DISC"]] for s in pool])
        picks = [int(np.argmin(np.linalg.norm(P - P.mean(0), axis=1)))]
        while len(picks) < min(want[g], len(P)):
            dist = np.min([np.linalg.norm(P - P[q], axis=1) for q in picks], axis=0)
            picks.append(int(np.argmax(dist)))
        out += [pool[q] for q in picks]
    return out


GROUPS = {"cooperative under both": ("cooperative", "cooperative"),
          "cooperative only under the selected pair": ("defective", "cooperative"),
          "defective under both": ("defective", "defective")}


def choose_starts(norm, margin=0.08, n_each=(3, 3, 2), step=0.05):
    """Starting points on a `step` grid for one norm, robust under both flows and both depth pairs.

    Groups: cooperative under both depth pairs, cooperative only under the
    selected pair, defective under both. A grid point is kept only if every
    verified grid point within `margin` (max-norm) has its outcome under both
    flows and both depth pairs. Points spread out by farthest-point sampling.
    """
    k_sel = RC.SELECTED[norm]
    labels = {}
    for tag, (k1, k2) in (("one", (1, 1)), ("sel", k_sel)):
        f, er, ep = basin_map(RC.case_name(norm, k1, k2, 1.0, 1.0))
        labels[tag] = (classify(er[:, 1]), classify(ep[:, 1]))
    m = int(round(1 / step))
    cand = np.array([(i, j, m - i - j) for i in range(1, m) for j in range(1, m - i)
                     if m - i - j >= 1], float) / m
    want = GROUPS
    chosen = []
    for (name, (o_one, o_sel)), k in zip(want.items(), n_each):
        good = []
        for p in cand:
            near = np.max(np.abs(f - p), axis=1) <= margin
            if near.sum() < 3:
                continue
            if all(np.all(lab[near] == o) for o, (lr, lp) in ((o_one, labels["one"]), (o_sel, labels["sel"]))
                   for lab in (lr, lp)):
                good.append(p)
        good = np.array(good)
        picks = []
        if len(good):
            picks.append(good[np.argmin(np.linalg.norm(good - good.mean(0), axis=1))])
            while len(picks) < min(k, len(good)):
                dist = np.min([np.linalg.norm(good - q, axis=1) for q in picks], axis=0)
                picks.append(good[np.argmax(dist)])
        chosen += [dict(f_ALLC=round(q[0], 4), f_ALLD=round(q[1], 4), f_DISC=round(q[2], 4), kind=name)
                   for q in picks]
    return chosen


# ----------------------------------------------------------------------------
# Stochastic runs
# ----------------------------------------------------------------------------
def folder(norm, k1, k2, N=N_POP):
    d = OUT / f"{norm}_k1-{k1}_k2-{k2}_N-{N}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def run(norm, k1, k2, starts, replicates=3, N=N_POP, beta_total=BETA_TOTAL,
        max_updates=300_000, burnin_sweeps=100, sample_sweeps=300, base_seed=20261208):
    model = E.ReputationModel(norm, k1, k2, 1.0, 1.0, N=N, burnin_sweeps=burnin_sweeps,
                              sample_sweeps=sample_sweeps, base_seed=base_seed)
    out = folder(norm, k1, k2, N)
    case = RC.case_name(norm, k1, k2, 1.0, 1.0)
    rows, summ = [], []
    t0 = time.time()
    for a, s in enumerate(starts, 1):
        n0 = RC.counts_from_cdz((s["f_ALLC"], s["f_ALLD"], s["f_DISC"]), N)
        for r in range(replicates):
            path, why = E.evolve(model, n0, omega=beta_total * (N - 1), rule="fermi",
                                 stop_when_alld_extinct=False, max_updates=max_updates,
                                 seed=base_seed + 1000 * a + r)
            for t, nc, nd, nz in path:
                rows.append((a, r, t, nc, nd, nz))
            end = path[-1, 1:]
            summ.append(dict(init=a, replicate=r, kind=s["kind"], start_ALLC=n0[0],
                             start_ALLD=n0[1], start_DISC=n0[2], end_ALLC=end[0], end_ALLD=end[1],
                             end_DISC=end[2], updates=int(path[-1, 0]), stop=why))
            print(f"[{norm} ({k1},{k2})] init {a} rep {r}: {tuple(n0)} -> {tuple(end)} "
                  f"({why}, {path[-1, 0]} updates; {time.time() - t0:.0f} s, "
                  f"{len(model.cache)} compositions)", flush=True)
    traj = pd.DataFrame(rows, columns=["init", "replicate", "update", "n_ALLC", "n_ALLD", "n_DISC"])
    traj.to_csv(out / "trajectories.csv", index=False)
    summ = pd.DataFrame(summ)
    # deterministic predictions from the start (replicator and pairwise flow)
    f, rep, pw = _flows(case, beta_total * (N - 1))
    S = summ[["start_ALLC", "start_ALLD", "start_DISC"]].to_numpy(float) / N
    summ["replicator"] = classify(_rk4(rep, S.copy(), 0.5, 4000)[:, 1])
    summ["pairwise_flow"] = classify(_rk4(pw, S.copy(), 0.05, 4000)[:, 1])
    summ["simulated"] = classify(summ["end_ALLD"] / N)
    summ["agree"] = summ["simulated"] == summ["replicator"]
    summ.to_csv(out / "trajectory_summary.csv", index=False)
    RC.save_cache(model, out)
    cfg = dict(norm=norm, k1=k1, k2=k2, alpha=1.0, beta=1.0, N=N, e1=E1, e2=0.02, b=B, c=C,
               update_rule="pairwise comparison (Fermi), beta on payoffs accumulated over N-1 partners",
               beta_total=beta_total, replicates=replicates, max_updates=max_updates,
               burnin_sweeps=burnin_sweeps, sample_sweeps=sample_sweeps, base_seed=base_seed,
               starts=starts)
    (out / "config.json").write_text(json.dumps(cfg, indent=1))
    return traj, summ


def run_edge(norm, k1, k2, f_allc=(0.6, 0.02), replicates=3, N=N_POP, beta_total=BETA_TOTAL,
             max_updates=200_000, burnin_sweeps=100, sample_sweeps=300, base_seed=20261209):
    """Runs that start on the ALLC-DISC edge (no ALLD), for the stable edge mixture of SS.

    Without mutation, a population that loses ALLC on its way from the interior
    cannot regain it, so the edge equilibrium is tested from the edge itself.
    """
    model = E.ReputationModel(norm, k1, k2, 1.0, 1.0, N=N, burnin_sweeps=burnin_sweeps,
                              sample_sweeps=sample_sweeps, base_seed=20261208)
    out = OUT / "edge" / f"{norm}_k1-{k1}_k2-{k2}_N-{N}"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for a, fc in enumerate(f_allc, 1):
        n0 = (round(fc * N), 0, N - round(fc * N))
        for r in range(replicates):
            path, why = E.evolve(model, n0, omega=beta_total * (N - 1), rule="fermi",
                                 stop_when_alld_extinct=False, max_updates=max_updates,
                                 seed=base_seed + 1000 * a + r)
            rows += [(norm, k1, k2, a, r, t, nc, nd, nz) for t, nc, nd, nz in path]
            print(f"[edge {norm} ({k1},{k2})] start {n0} rep {r}: end {tuple(path[-1, 1:])} ({why})",
                  flush=True)
    df = pd.DataFrame(rows, columns=["norm", "k1", "k2", "init", "replicate", "update",
                                     "n_ALLC", "n_ALLD", "n_DISC"])
    df.to_csv(out / "trajectories.csv", index=False)
    RC.save_cache(model, out)
    return df


# ----------------------------------------------------------------------------
# Figure
# ----------------------------------------------------------------------------
COOP_COL, DEF_COL, BASIN_COL = "#1f5fa8", "#c0392b", "#dbe7f5"


def xy(fc, fd, fz):
    return np.asarray(fc) + 0.5 * np.asarray(fz), np.sqrt(3) / 2 * np.asarray(fz)


def draw_panel(ax, norm, k1, k2, N=N_POP, show_basin=True):
    import matplotlib.tri as mtri
    case = RC.case_name(norm, k1, k2, 1.0, 1.0)
    if show_basin:
        f, er, _ = basin_map(case)
        X, Y = xy(*f.T)
        coop = (classify(er[:, 1]) == "cooperative").astype(float)
        ax.tricontourf(mtri.Triangulation(X, Y), coop, levels=[0.5, 1.5], colors=[BASIN_COL], zorder=0)
    tri = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3) / 2], [0, 0]])
    ax.plot(tri[:, 0], tri[:, 1], color="0.15", lw=0.8, zorder=1)
    for (x, y), lab, ha, va in [((0, 0), "ALLD", "center", "top"), ((1, 0), "ALLC", "center", "top"),
                                ((0.5, np.sqrt(3) / 2), "DISC", "center", "bottom")]:
        ax.text(x, y + (0.03 if va == "bottom" else -0.03), lab, ha=ha, va=va)
    d = folder(norm, k1, k2, N)
    traj = pd.read_csv(d / "trajectories.csv")
    summ = pd.read_csv(d / "trajectory_summary.csv").set_index(["init", "replicate"])
    for (a, r), g in traj.groupby(["init", "replicate"]):
        col = COOP_COL if summ.loc[(a, r), "simulated"] == "cooperative" else DEF_COL
        x, y = xy(g["n_ALLC"] / N, g["n_ALLD"] / N, g["n_DISC"] / N)
        ax.plot(x, y, color=col, lw=0.9, alpha=0.85, zorder=3, solid_capstyle="round")
    for _, s in summ.reset_index().drop_duplicates("init").iterrows():
        x, y = xy(s["start_ALLC"] / N, s["start_ALLD"] / N, s["start_DISC"] / N)
        ax.plot(x, y, "x", ms=4.5, mew=1.1, color="k", zorder=5)
    eq = pd.read_csv(RC.MF_DIR / "equilibria.csv")
    for _, e in eq[eq["case"] == case].iterrows():
        x, y = xy(e["f_ALLC"], e["f_ALLD"], e["f_DISC"])
        ax.plot(x, y, "o", ms=4.5, mew=0.9, mec="k", mfc="k" if bool(e["marker_filled"]) else "white",
                zorder=6, clip_on=False)
    ax.set_xlim(-0.1, 1.1)
    ax.set_ylim(-0.12, 0.96)
    ax.set_aspect("equal")
    ax.axis("off")


def figure_all(path=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    fig, axes = plt.subplots(2, 4, figsize=(7.2, 4.1))
    for col, norm in enumerate(("SC", "SH", "SJ", "SS")):
        for row, (k1, k2) in enumerate([(1, 1), RC.SELECTED[norm]]):
            ax = axes[row, col]
            if (folder(norm, k1, k2) / "trajectory_summary.csv").exists():
                draw_panel(ax, norm, k1, k2)
            else:
                ax.axis("off")
            ax.set_title(f"{NAMES[norm]}, $({k1},{k2})$", fontsize=8, loc="center", pad=8)
    axes[0, 0].text(-0.12, 1.12, "a", transform=axes[0, 0].transAxes, fontweight="bold", fontsize=10)
    axes[1, 0].text(-0.12, 1.12, "b", transform=axes[1, 0].transAxes, fontweight="bold", fontsize=10)
    handles = [Patch(color=BASIN_COL, label="Cooperative basin, replicator dynamics (Fig. 3)"),
               Line2D([], [], color=COOP_COL, lw=1.2, label="Simulation: ALLD goes extinct"),
               Line2D([], [], color=DEF_COL, lw=1.2, label="Simulation: ALLD persists"),
               Line2D([], [], ls="", marker="x", color="k", label="Initial composition"),
               Line2D([], [], ls="", marker="o", mfc="k", mec="k", label="Stable equilibrium"),
               Line2D([], [], ls="", marker="o", mfc="white", mec="k", label="Unstable equilibrium")]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=7,
               bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.93, bottom=0.14, wspace=0.08, hspace=0.25)
    if path:
        fig.savefig(path, bbox_inches="tight")
    return fig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--norm", choices=list(NAMES))
    ap.add_argument("--k1", type=int)
    ap.add_argument("--k2", type=int)
    ap.add_argument("--replicates", type=int, default=3)
    ap.add_argument("--max-updates", type=int, default=300_000)
    ap.add_argument("--figure", action="store_true")
    a = ap.parse_args()
    if a.norm:
        starts_file = VAL / "initial_points_simplex.json"
        starts = json.loads(starts_file.read_text()) if starts_file.exists() else {}
        if a.norm not in starts:
            starts[a.norm] = choose_starts_8(a.norm)
            starts_file.write_text(json.dumps(starts, indent=1))
        run(a.norm, a.k1, a.k2, starts[a.norm], replicates=a.replicates, max_updates=a.max_updates)
    if a.figure:
        figure_all(OUT / "figure_simplex.pdf")


if __name__ == "__main__":
    main()

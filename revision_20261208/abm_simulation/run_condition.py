"""
Run the finite-population validation for ONE condition of Fig. 3 and draw its
supplementary panel.

Usage (from this folder):
    python run_condition.py --norm SS --k1 1 --k2 2            # selected depth pair
    python run_condition.py --norm SJ --k1 1 --k2 1            # symmetric one-step

Steps (each can be run on its own from Python):
    run_trajectories   pairwise-comparison trajectories from 8 initial points
    run_edge_test      ALLC-DISC edge: Pi_ALLC - Pi_DISC at fixed compositions
    make_figure        simplex with simulated and mean-field trajectories,
                       plus the edge panel when the edge test was run

Mean-field trajectories are integrated on the verified replicator field in
../../verified/figure3_ed2-ed5_ed9/data/simplex_dynamics (all-good reputations).
"""

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

import abm_engine as E

HERE = Path(__file__).resolve().parent


def _first_dir(candidates, required):
    """First candidate folder that holds `required`; works for the repository layout
    (revision_20261208/{abm_simulation,figure3}, verified/...) and for a local copy where
    abm_simulation/ and figure3/ (or Figure3/) sit side by side without verified/."""
    for c in candidates:
        if c is not None and (Path(c) / required).exists():
            return Path(c).resolve()
    raise FileNotFoundError(f"{required} not found in any of: " + ", ".join(str(c) for c in candidates if c))


FIG3 = _first_dir([HERE.parent / "figure3", HERE.parent / "Figure3"], "data")
MF_DIR = _first_dir([HERE.parents[1] / "verified" / "figure3_ed2-ed5_ed9" / "data" / "simplex_dynamics",
                     FIG3 / "data" / "simplex_dynamics"], "equilibria.csv")


def _engine_dir():
    """Folder of the verified engine (irsim.py + irsim.c). irsim.py recompiles libirsim.so with `cc` when
    the library is missing or older than irsim.c, so a folder whose library is already built and up to
    date is preferred: a copied irsim.c is newer than the library and would trigger a compilation.
    The environment variable IRSIM_ENGINE overrides the search."""
    if os.environ.get("IRSIM_ENGINE"):
        return _first_dir([os.environ["IRSIM_ENGINE"]], "irsim.py")
    cands = [HERE.parents[1] / "verified" / "engine", FIG3, HERE.parent, HERE]
    for c in cands:
        lib, src = c / "libirsim.so", c / "irsim.c"
        if (c / "irsim.py").is_file() and lib.is_file() and src.is_file() \
                and lib.stat().st_mtime >= src.stat().st_mtime:
            return c.resolve()
    return _first_dir(cands, "irsim.py")


ENGINE = _engine_dir()

# initial points of the original notebook, given as (ALLD, ALLC, DISC)
INIT_POINTS_DCZ = [(0.55, 0.15, 0.30), (0.40, 0.40, 0.20), (0.30, 0.60, 0.10),
                   (0.20, 0.50, 0.30), (0.25, 0.35, 0.40), (0.30, 0.17, 0.53),
                   (0.08, 0.30, 0.62), (0.10, 0.10, 0.80)]

SELECTED = {"SC": (2, 0), "SH": (3, 0), "SJ": (4, 3), "SS": (1, 2)}


def case_name(norm, k1, k2, alpha, beta):
    if (k1, k2) == (1, 1) and alpha == 1 and beta == 1:
        return f"one_step_{norm}"
    if (k1, k2) == SELECTED[norm] and alpha == 1 and beta == 1:
        return f"multi_step_{norm}"
    return None


def out_dir(norm, k1, k2, alpha, beta, N, omega, rule="local"):
    d = HERE / "results" / f"{norm}_k1-{k1}_k2-{k2}_a-{alpha:g}_b-{beta:g}_N-{N}_w-{omega:g}_{rule}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def counts_from_cdz(f, N):
    """(ALLC, ALLD, DISC) frequencies -> integer counts summing to N."""
    n_c, n_d = round(f[0] * N), round(f[1] * N)
    return (n_c, n_d, N - n_c - n_d)


def default_starts():
    return [(c, d, z) for d, c, z in INIT_POINTS_DCZ]


def to_counts(dcz, N):
    d, c, _ = dcz
    n_c, n_d = round(c * N), round(d * N)
    return (n_c, n_d, N - n_c - n_d)


# ----------------------------------------------------------------------------
def run_trajectories(model, omega, folder, replicates=3, max_updates=2_000_000,
                     stop_when_alld_extinct=True, rule="local", label="simulated payoffs",
                     tag="", starts=None):
    """Trajectories from the 8 initial points; `model` is a ReputationModel
    (simulated payoffs) or a MeanFieldPayoffs (mean-field payoffs)."""
    rows, summary = [], []
    t0 = time.time()
    starts = starts or default_starts()
    for ip, f0 in enumerate(starts, start=1):
        n0 = counts_from_cdz(f0, model.N)
        for rep in range(replicates):
            traj, reason = E.evolve(model, n0, omega=omega, max_updates=max_updates,
                                    stop_when_alld_extinct=stop_when_alld_extinct,
                                    seed=1000 * ip + rep, rule=rule)
            df = pd.DataFrame(traj, columns=["update", "n_ALLC", "n_ALLD", "n_DISC"])
            df["init"], df["replicate"], df["payoffs"] = ip, rep, label
            rows.append(df)
            end = traj[-1, 1:]
            summary.append(dict(init=ip, replicate=rep, start_ALLC=n0[0], start_ALLD=n0[1],
                                start_DISC=n0[2], end_ALLC=end[0], end_ALLD=end[1],
                                end_DISC=end[2], updates=int(traj[-1, 0]), stop=reason))
            print(f"[{label}] init {ip} rep {rep}: {n0} -> {tuple(int(x) for x in end)} ({reason}, "
                  f"{int(traj[-1, 0])} updates; {time.time() - t0:.0f} s, "
                  f"{len(model.cache)} compositions)", flush=True)
    pd.concat(rows, ignore_index=True).to_csv(folder / f"trajectories{tag}.csv", index=False)
    pd.DataFrame(summary).to_csv(folder / f"trajectory_summary{tag}.csv", index=False)
    if hasattr(model, "simulate"):          # simulated reputations: keep the payoff table
        save_cache(model, folder)
    return pd.DataFrame(summary)


def outcome(f_allc, f_alld, f_disc):
    if f_alld > 0.5:
        return "ALLD"
    if f_alld < 0.01:
        return "ALLC-DISC edge"
    return "other"


def compare_outcomes(folder, N, case, starts=None):
    """Outcome of each trajectory (both payoff types) next to the deterministic one."""
    starts = [np.array(counts_from_cdz(p, N)) / N for p in (starts or default_starts())]
    det = meanfield_trajectories(case, starts)
    rows = []
    for tag, label in [("_meanfield", "mean-field payoffs"), ("", "simulated payoffs")]:
        f = folder / f"trajectories{tag}.csv"
        if not f.exists():
            continue
        traj = pd.read_csv(f)
        for (ip, rep), g in traj.groupby(["init", "replicate"]):
            last = g.iloc[-1]
            end = np.array([last["n_ALLC"], last["n_ALLD"], last["n_DISC"]], float) / N
            rows.append(dict(payoffs=label, init=ip, replicate=rep,
                             end_f_ALLC=end[0], end_f_ALLD=end[1], end_f_DISC=end[2],
                             outcome=outcome(*end), deterministic=outcome(*det[ip - 1][-1])))
    df = pd.DataFrame(rows)
    df["agree"] = df.outcome == df.deterministic
    df.to_csv(folder / "outcome_comparison.csv", index=False)
    return df


def save_cache(model, folder):
    rows = []
    for n, (pay, rep) in model.cache.items():
        rows.append(dict(n_ALLC=n[0], n_ALLD=n[1], n_DISC=n[2],
                         pi_ALLC=pay[0], pi_ALLD=pay[1], pi_DISC=pay[2],
                         r_ALLC=rep[0], r_ALLD=rep[1], r_DISC=rep[2]))
    pd.DataFrame(rows).sort_values(["n_ALLC", "n_ALLD"]).to_csv(
        folder / "composition_payoffs.csv", index=False)


# ----------------------------------------------------------------------------
def run_edge_test(model, folder, n_allc_grid=(1, 5, 10, 15, 20, 25, 30, 40, 50),
                  replicates=8, burnin_sweeps=200, sample_sweeps=2000):
    """Pi_ALLC - Pi_DISC on the ALLC-DISC edge (no ALLD), at fixed compositions.

    Each replicate is an independent reputation run from all-good; the
    standard error is taken across replicates. The finite-N mean-field value
    uses the mean-field stationary reputations with payoffs over the other
    N-1 individuals, exactly as the agent-based payoffs are defined.
    """
    rows = []
    t0 = time.time()
    for n_c in n_allc_grid:
        n = (n_c, 0, model.N - n_c)
        diffs = []
        for rep in range(replicates):
            pay, _ = model.simulate(n, replicate=100 + rep, burnin_sweeps=burnin_sweeps,
                                    sample_sweeps=sample_sweeps)
            m = np.nanmean(pay, axis=0)
            diffs.append(m[E.ALLC] - m[E.DISC])
        diffs = np.array(diffs)
        mf_n, _ = E.meanfield_payoffs(n, model, finite_N=True)
        mf_inf, _ = E.meanfield_payoffs(n, model, finite_N=False)
        rows.append(dict(n_ALLC=n_c, f_ALLC=n_c / model.N,
                         abm_mean=diffs.mean(), abm_se=diffs.std(ddof=1) / np.sqrt(replicates),
                         mf_finite_N=mf_n[E.ALLC] - mf_n[E.DISC],
                         mf_infinite_N=mf_inf[E.ALLC] - mf_inf[E.DISC],
                         replicates=replicates, sample_sweeps=sample_sweeps))
        r = rows[-1]
        print(f"n_ALLC={n_c:3d}: ABM {r['abm_mean']:+.5f} ± {r['abm_se']:.5f} | "
              f"MF finite-N {r['mf_finite_N']:+.5f} | MF infinite {r['mf_infinite_N']:+.5f} "
              f"({time.time() - t0:.0f} s)", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(folder / "edge_payoff_difference.csv", index=False)
    return df


def edge_root(f, y):
    """Linear interpolation of the first sign change of y(f), or None."""
    s = np.sign(y)
    idx = np.flatnonzero(s[:-1] * s[1:] < 0)
    if len(idx) == 0:
        return None
    i = idx[0]
    return f[i] - y[i] * (f[i + 1] - f[i]) / (y[i + 1] - y[i])


# ----------------------------------------------------------------------------
def simplex_xy(f_allc, f_alld, f_disc):
    """ALLD bottom left, ALLC bottom right, DISC top (as in Fig. 3)."""
    return np.asarray(f_allc) + 0.5 * np.asarray(f_disc), np.sqrt(3) / 2 * np.asarray(f_disc)


def meanfield_trajectories(case, starts, t_max=20000.0):
    """Integrate the verified replicator field from each start (frequencies)."""
    from scipy.interpolate import LinearNDInterpolator
    from scipy.integrate import solve_ivp
    d = np.load(MF_DIR / f"{case}.npz")
    f, rhs = d["frequencies"], d["rhs"]          # columns: ALLC, ALLD, DISC
    interp = LinearNDInterpolator(f[:, [0, 2]], rhs[:, [0, 2]])

    def field(_, y):
        v = interp(np.array([[y[0], y[1]]]))[0]       # shape (2,): (dfC/dt, dfZ/dt)
        return np.zeros(2) if not np.all(np.isfinite(v)) else v

    def slow(_, y):
        return np.linalg.norm(field(_, y)) - 1e-6
    slow.terminal = True
    out = []
    for s in starts:
        sol = solve_ivp(field, (0, t_max), [s[0], s[2]], events=slow, max_step=2.0,
                        rtol=1e-7, atol=1e-9)
        fc, fz = sol.y
        out.append(np.column_stack([fc, 1 - fc - fz, fz]))
    return out


def _draw_simplex(ax, traj, N, mf, eq, col, legend_label, starts=None):
    tri = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3) / 2], [0, 0]])
    ax.plot(tri[:, 0], tri[:, 1], color="0.2", lw=0.8)
    for (x, y), lab, ha, va in [((0, 0), "ALLD", "right", "top"), ((1, 0), "ALLC", "left", "top"),
                                ((0.5, np.sqrt(3) / 2), "DISC", "center", "bottom")]:
        ax.text(x, y + (0.02 if va == "bottom" else -0.02), lab, ha=ha, va=va)
    mf_col = "0.35"
    for path in mf:
        x, y = simplex_xy(path[:, 0], path[:, 1], path[:, 2])
        ax.plot(x, y, color=mf_col, lw=1.0, ls=(0, (3, 2)), zorder=2)
    for _, g in traj.groupby(["init", "replicate"]):
        x, y = simplex_xy(g["n_ALLC"] / N, g["n_ALLD"] / N, g["n_DISC"] / N)
        ax.plot(x, y, color=col, lw=0.8, alpha=0.55, zorder=3)
        ax.plot(x[-1], y[-1], "o", ms=2.5, color=col, zorder=4)
    for p in (starts or default_starts()):
        x, y = simplex_xy(*(np.array(counts_from_cdz(p, N)) / N))
        ax.plot(x, y, "x", ms=5, mew=1.2, color="k", zorder=5)
    for _, r in eq.iterrows():
        x, y = simplex_xy(r["f_ALLC"], r["f_ALLD"], r["f_DISC"])
        ax.plot(x, y, "o", ms=6, mew=1.0, mec="k", mfc="k" if bool(r["marker_filled"]) else "white",
                zorder=6)
    ax.set_xlim(-0.08, 1.08)
    ax.set_ylim(-0.08, 0.95)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.plot([], [], color=col, lw=1.2, label=legend_label)
    ax.plot([], [], color=mf_col, lw=1.0, ls=(0, (3, 2)), label="Replicator dynamics")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=1, handlelength=1.8)


def make_comparison_figure(folder, norm, k1, k2, alpha, beta, N, starts=None):
    """a: finite-N chain with mean-field payoffs; b: with simulated reputations."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    case = case_name(norm, k1, k2, alpha, beta)
    start_f = [np.array(counts_from_cdz(p, N)) / N for p in (starts or default_starts())]
    mf = meanfield_trajectories(case, start_f)
    eq = pd.read_csv(MF_DIR / "equilibria.csv")
    eq = eq[eq["case"] == case]
    names = {"SC": "Scoring", "SH": "Shunning", "SJ": "Stern judging", "SS": "Simple standing"}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.6))
    for ax, tag, label, col, letter, title in [
            (axes[0], "_meanfield", f"N = {N}, mean-field payoffs", "#c26a00", "a",
             "Mean-field payoffs"),
            (axes[1], "", f"N = {N}, simulated reputations", "#1f5fa8", "b",
             "Simulated private reputations")]:
        traj = pd.read_csv(folder / f"trajectories{tag}.csv")
        _draw_simplex(ax, traj, N, mf, eq, col, label, starts)
        ax.set_title(title, loc="left")
        ax.text(-0.04, 1.02, letter, transform=ax.transAxes, fontweight="bold", va="bottom")
    fig.suptitle(f"{names[norm]}, $(k_1,k_2)=({k1},{k2})$", x=0.02, ha="left")
    fig.savefig(folder / "figure.pdf", bbox_inches="tight")
    return fig


def choose_initial_points(norm, step=0.05, margin=0.1, n_each=(3, 3, 2)):
    """Starting points for one norm, chosen from the deterministic basins of Fig. 3b-c.

    Every grid point (frequencies in multiples of `step`, each >= step) is
    classified by where the replicator trajectory from it ends, under
    symmetric one-step inertia and under the selected depth pair. A point is
    kept only if every grid point within `margin` (max-norm in frequencies)
    has the same outcome in both conditions, so that it lies well inside its
    basins. Picked, spread out by farthest-point sampling:
      - cooperative under both depth pairs (n_each[0]),
      - cooperative only under the selected depth pair (n_each[1]),
      - ALLD under both (n_each[2]).
    Returns (list of (ALLC, ALLD, DISC) frequencies, table of all grid points).
    """
    m = int(round(1 / step))
    grid = np.array([(i, j, m - i - j) for i in range(1, m) for j in range(1, m - i)
                     if m - i - j >= 1], float) / m
    outcomes = {}
    for case in (f"one_step_{norm}", f"multi_step_{norm}"):
        ends = meanfield_trajectories(case, list(grid))
        outcomes[case] = np.array([outcome(*e[-1]) for e in ends])
    o1, o2 = outcomes[f"one_step_{norm}"], outcomes[f"multi_step_{norm}"]
    robust = np.ones(len(grid), bool)
    for a in range(len(grid)):
        near = np.max(np.abs(grid - grid[a]), axis=1) <= margin + 1e-9
        robust[a] = np.all(o1[near] == o1[a]) and np.all(o2[near] == o2[a])
    coop = "ALLC-DISC edge"
    groups = [(o1 == coop) & (o2 == coop), (o1 != coop) & (o2 == coop),
              (o1 == "ALLD") & (o2 == "ALLD")]
    names = ["cooperative under both", "cooperative only under selected", "ALLD under both"]
    chosen, kind = [], []
    for g, k, name in zip(groups, n_each, names):
        cand = grid[g & robust]
        picks = []
        if len(cand):
            centre = cand.mean(0)
            picks.append(cand[np.argmin(np.linalg.norm(cand - centre, axis=1))])
            while len(picks) < min(k, len(cand)):
                d = np.min([np.linalg.norm(cand - p, axis=1) for p in picks], axis=0)
                picks.append(cand[np.argmax(d)])
        chosen += [tuple(np.round(p, 4)) for p in picks]
        kind += [name] * len(picks)
    table = pd.DataFrame(grid, columns=["f_ALLC", "f_ALLD", "f_DISC"])
    table["one_step"], table["selected"], table["robust"] = o1, o2, robust
    return chosen, kind, table


def make_figure(folder, norm, k1, k2, alpha, beta, N, omega, edge=None):
    import glob as _glob, os, pathlib
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    traj = pd.read_csv(folder / "trajectories.csv")
    starts = [np.array(to_counts(p, N)) / N for p in INIT_POINTS_DCZ]
    case = case_name(norm, k1, k2, alpha, beta)
    mf = meanfield_trajectories(case, starts) if case else None
    eq = pd.read_csv(MF_DIR / "equilibria.csv")
    eq = eq[eq["case"] == case] if case else eq.iloc[0:0]

    two = edge is not None
    fig = plt.figure(figsize=(7.2 if two else 3.5, 3.2))
    ax = fig.add_axes([0.02, 0.06, 0.44, 0.84] if two else [0.04, 0.06, 0.92, 0.84])
    # simplex frame
    tri = np.array([[0, 0], [1, 0], [0.5, np.sqrt(3) / 2], [0, 0]])
    ax.plot(tri[:, 0], tri[:, 1], color="0.2", lw=0.8)
    for (x, y), lab, ha, va in [((0, 0), "ALLD", "right", "top"), ((1, 0), "ALLC", "left", "top"),
                                ((0.5, np.sqrt(3) / 2), "DISC", "center", "bottom")]:
        ax.text(x, y + (0.02 if va == "bottom" else -0.02), lab, ha=ha, va=va)
    abm_col, mf_col = "#1f5fa8", "0.35"
    if mf is not None:
        for path in mf:
            x, y = simplex_xy(path[:, 0], path[:, 1], path[:, 2])
            ax.plot(x, y, color=mf_col, lw=1.0, ls=(0, (3, 2)), zorder=2)
    for (ip, rep), g in traj.groupby(["init", "replicate"]):
        x, y = simplex_xy(g["n_ALLC"] / N, g["n_ALLD"] / N, g["n_DISC"] / N)
        ax.plot(x, y, color=abm_col, lw=0.8, alpha=0.55, zorder=3)
        ax.plot(x[-1], y[-1], "o", ms=2.5, color=abm_col, zorder=4)
    for s in starts:
        x, y = simplex_xy(*s)
        ax.plot(x, y, "x", ms=5, mew=1.2, color="k", zorder=5)
    for _, r in eq.iterrows():
        x, y = simplex_xy(r["f_ALLC"], r["f_ALLD"], r["f_DISC"])
        filled = bool(r["marker_filled"])
        ax.plot(x, y, "o", ms=6, mew=1.0, mec="k", mfc="k" if filled else "white", zorder=6)
    ax.set_xlim(-0.08, 1.08)
    ax.set_ylim(-0.08, 0.95)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.plot([], [], color=abm_col, lw=1.2, label=f"Simulation (N = {N})")
    if mf is not None:
        ax.plot([], [], color=mf_col, lw=1.0, ls=(0, (3, 2)), label="Mean field")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, handlelength=1.8)
    names = {"SC": "Scoring", "SH": "Shunning", "SJ": "Stern judging", "SS": "Simple standing"}
    ax.set_title(f"{names[norm]}, $(k_1,k_2)=({k1},{k2})$", loc="left")
    ax.text(-0.06, 0.97, "a", transform=ax.transAxes, fontweight="bold", va="bottom")
    if two:
        ax2 = fig.add_axes([0.58, 0.18, 0.40, 0.68])
        ax2.text(-0.22, 1.04, "b", transform=ax2.transAxes, fontweight="bold", va="bottom")
        f = edge["f_ALLC"].to_numpy()
        ax2.axhline(0, color="0.6", lw=0.8)
        model = E.ReputationModel(norm, k1, k2, alpha, beta, N=N)
        grid = np.arange(1, int(edge["n_ALLC"].max()) + 1)
        mf_fin = [np.subtract(*E.meanfield_payoffs((n, 0, N - n), model, True)[0][[0, 2]]) for n in grid]
        mf_inf = [np.subtract(*E.meanfield_payoffs((n, 0, N - n), model, False)[0][[0, 2]]) for n in grid]
        ax2.plot(grid / N, 1e3 * np.array(mf_inf), color=mf_col, lw=1.0, ls=(0, (3, 2)),
                 label="Mean field, infinite N")
        ax2.plot(grid / N, 1e3 * np.array(mf_fin), color="k", lw=1.0,
                 label=f"Mean field, N = {N}")
        ax2.errorbar(f, 1e3 * edge["abm_mean"], yerr=1e3 * 1.96 * edge["abm_se"], fmt="o",
                     ms=3.5, color=abm_col, capsize=2, lw=0.9, label="Simulation (95% CI)")
        ax2.set_xlabel("Frequency of ALLC on the ALLC–DISC edge")
        ax2.set_ylabel(r"$\Pi_{\rm ALLC}-\Pi_{\rm DISC}$ ($\times10^{-3}$)")
        ax2.set_title("Payoff difference on the ALLC–DISC edge", loc="left")
        ax2.legend(loc="upper right")
        ax2.margins(x=0.04)
        ax2.spines[["top", "right"]].set_visible(False)
    fig.savefig(folder / "figure.pdf", bbox_inches="tight")
    return fig


# ----------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--norm", required=True, choices=list(E.NORM_PQ))
    ap.add_argument("--k1", type=int, required=True)
    ap.add_argument("--k2", type=int, required=True)
    ap.add_argument("--alpha", type=float, default=1.0)
    ap.add_argument("--beta", type=float, default=1.0)
    ap.add_argument("--N", type=int, default=100)
    ap.add_argument("--omega", type=float, default=1.0)
    ap.add_argument("--replicates", type=int, default=3)
    ap.add_argument("--rule", default="local", choices=["local", "fermi"])
    ap.add_argument("--starts", default=str(HERE / "results" / "validation" / "initial_points.json"),
                    help="JSON with starting points per norm (from choose_initial_points); "
                         "falls back to the 8 points of the original notebook")
    ap.add_argument("--edge", action="store_true", help="also run the ALLC-DISC edge test")
    a = ap.parse_args()
    model = E.ReputationModel(a.norm, a.k1, a.k2, a.alpha, a.beta, N=a.N)
    folder = out_dir(a.norm, a.k1, a.k2, a.alpha, a.beta, a.N, a.omega, a.rule)
    json.dump(vars(a) | dict(burnin_sweeps=model.burnin_sweeps,
                             sample_sweeps=model.sample_sweeps, e1=model.e1, e2=model.e2,
                             b=model.b, c=model.c, base_seed=model.base_seed),
              open(folder / "config.json", "w"), indent=2)
    starts = None
    if Path(a.starts).exists():
        table = json.load(open(a.starts)).get(a.norm)
        if table:
            starts = [(s["f_ALLC"], s["f_ALLD"], s["f_DISC"]) for s in table]
    mfp = E.MeanFieldPayoffs(a.norm, a.k1, a.k2, a.alpha, a.beta, N=a.N)
    run_trajectories(mfp, a.omega, folder, replicates=a.replicates, rule=a.rule,
                     label="mean-field payoffs", tag="_meanfield", starts=starts)
    run_trajectories(model, a.omega, folder, replicates=a.replicates, rule=a.rule, starts=starts)
    case = case_name(a.norm, a.k1, a.k2, a.alpha, a.beta)
    if case:
        print(compare_outcomes(folder, a.N, case, starts).groupby("payoffs")["agree"].agg(["sum", "count"]))
        make_comparison_figure(folder, a.norm, a.k1, a.k2, a.alpha, a.beta, a.N, starts)
    if a.edge:
        run_edge_test(model, folder)


if __name__ == "__main__":
    main()

"""
Agent-based counterparts of Fig. 3b-c (stand-alone version: everything is in this folder).

Eight conditions: SC (1,1), (2,0); SH (1,1), (3,0); SJ (1,1), (4,3); SS (1,1), (1,2), with full inertia
(alpha = beta = 1), e1 = e2 = 0.02, b = 5, c = 1.

Contents
  Replicator side (verified engine irsim.c / irsim.py, copied unchanged except for compiler messages)
    basin_map            final state of the replicator dynamics from every point of a triangular lattice
                         (spacing 1/60, time step 0.05); cooperative basin = final realized cooperation >= 0.01
    refined_boundary     basin boundary located on every lattice edge between the two classes by bisection
                         (5 steps, ~5e-4), for the smooth shading of basin_shading.py
    edge_reversals       points where the flow on an edge reverses at a jump of the all-good reputation branch
    check_equilibria     residual of the replicator equation at the saved equilibria (data/equilibria.csv)
  Agent-based side (abm_engine.py)
    run                  finite population (N = 100), private reputations simulated at every composition,
                         Fermi pairwise imitation (beta = 10, per-interaction payoffs), stop at the first
                         extinction, then the deterministic replicator flow along that edge
    simulate_intended    intended cooperation at the stable cooperative state, from simulated records
  Figures
    draw_panel, save_panel, figure_all (Fig. 3 panel size, Arial 7.5 pt)

data/ holds the cached replicator results so that the figures can be drawn without the C engine; they are
recomputed into the same files when a function is called with recompute=True. data/equilibria.csv comes
from the verified Fig. 3 analysis (equilibrium search with stability classification); check_equilibria
re-checks it with the engine.
"""

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import abm_engine as E            # noqa: E402
import basin_shading as BS        # noqa: E402

DATA = ROOT / "data"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"

NORMS = ("SC", "SH", "SJ", "SS")
NAMES = {"SC": "Scoring", "SH": "Shunning", "SJ": "Stern Judging", "SS": "Simple Standing"}
SELECTED = {"SC": (2, 0), "SH": (3, 0), "SJ": (4, 3), "SS": (1, 2)}
CONDITIONS = [(n, *k) for n in NORMS for k in [(1, 1), SELECTED[n]]]
E1, E2, B, C, ALPHA, BETA_INERTIA = 0.02, 0.02, 5.0, 1.0, 1.0, 1.0
N_POP = 100
BETA = 10.0                         # Fermi selection strength
COOP_CUT = 0.01 / (1 - E1)          # on intended cooperation (realized cooperation >= 0.01)
LATTICE_M = 60
BASIN_DT = 0.05
BISECTIONS = 5


def regime(k1, k2):
    return "one_step" if (k1, k2) == (1, 1) else "multi_step"


def case_name(norm, k1, k2):
    return f"{regime(k1, k2)}_{norm}"


def _irsim():
    import irsim
    return irsim


def engine_params(norm, k1, k2):
    return _irsim().params(norm, k1, k2, ALPHA, BETA_INERTIA, E1, E2, B, C)


# ----------------------------------------------------------------------------
# Replicator dynamics: basins, boundary, edge reversals, equilibria
# ----------------------------------------------------------------------------
def lattice(M=LATTICE_M):
    """(ALLC, ALLD, DISC) = (i/M, j/M, 1 - (i+j)/M), in the order assumed by basin_shading.py."""
    return np.array([(i / M, j / M, 1.0 - (i + j) / M) for i in range(M + 1) for j in range(M + 1 - i)])


def basin_map(norm, k1, k2, recompute=False):
    """Final replicator state (engine columns: f(3), r(3), intended cooperation, steps, max|f_dot|) from
    every lattice point, cached in data/basins/<case>.npz."""
    path = DATA / "basins" / f"{case_name(norm, k1, k2)}.npz"
    if path.is_file() and not recompute:
        with np.load(path) as s:
            if float(s["dt"]) == BASIN_DT and int(s["depth"]) == LATTICE_M:
                return s["lattice"], s["final"]
    lat = lattice()
    out, info = _irsim().run(engine_params(norm, k1, k2), lat, dt=BASIN_DT)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, lattice=lat, final=out[0], info=info, dt=BASIN_DT, depth=LATTICE_M)
    return lat, out[0]


def lattice_classes(lat, final):
    """Cooperative (True) or not at every lattice point; points on the simplex boundary (a strategy absent)
    take the class of the nearest interior point, since they bound no area."""
    coop = final[:, 6] >= COOP_CUT
    edge = lat.min(axis=1) < 1e-12
    nearest = np.argmin(((lat[edge][:, None, :] - lat[~edge][None]) ** 2).sum(-1), axis=1)
    coop[edge] = coop[~edge][nearest]
    return coop


def refined_boundary(norm, k1, k2, recompute=False):
    """Boundary crossings on all mixed lattice edges by bisection with the engine (same time step and rule
    as the lattice), cached in data/basins_refined/<case>.npz. Returns (classes, edges, points)."""
    lat, final = basin_map(norm, k1, k2)
    coop = lattice_classes(lat, final)
    path = DATA / "basins_refined" / f"{case_name(norm, k1, k2)}.npz"
    if path.is_file() and not recompute:
        with np.load(path) as s:
            if float(s["dt"]) == BASIN_DT and int(s["depth"]) == LATTICE_M and int(s["bisections"]) == BISECTIONS:
                return coop, s["edges"], s["points"]
    p = engine_params(norm, k1, k2)
    classify = lambda F: _irsim().run(p, F, dt=BASIN_DT)[0][0][:, 6] >= COOP_CUT
    edges, points = BS.refine_crossings(classify, lat, coop, LATTICE_M, BISECTIONS)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, edges=edges, points=points, dt=BASIN_DT, depth=LATTICE_M, bisections=BISECTIONS)
    return coop, edges, points


EDGES = {"ALLC-DISC": (0, 2), "ALLD-DISC": (1, 2), "ALLC-ALLD": (0, 1)}


def payoffs(f, R):
    """Expected payoffs (ALLC, ALLD, DISC) per interaction at compositions f with reputations R."""
    g = (f * R).sum(1)
    return (1 - E1) * np.column_stack((B * (f[:, 0] + f[:, 2] * R[:, 0]) - C,
                                       B * (f[:, 0] + f[:, 2] * R[:, 1]),
                                       B * (f[:, 0] + f[:, 2] * R[:, 2]) - C * g))


def edge_reversals(norm, k1, k2, points=20000, jump=1e-2):
    """Points where the flow on an edge changes direction at a jump of the all-good reputation branch.
    They are not roots of the payoff difference (so not in equilibria.csv) but bound the basin.
    repelling=True (open marker): the flow leaves the point on both sides; False (filled): it arrives."""
    irsim = _irsim()
    p = engine_params(norm, k1, k2)
    t = np.linspace(.5 / points, 1 - .5 / points, points)
    found = []
    for name, (i, j) in EDGES.items():
        f = np.zeros((points, 3)); f[:, i] = t; f[:, j] = 1 - t
        R, _ = irsim.reputations(p, f)
        d = payoffs(f, R)[:, i] - payoffs(f, R)[:, j]          # > 0: strategy i grows
        for k in np.flatnonzero(np.sign(d[:-1]) * np.sign(d[1:]) < 0):
            if np.abs(R[k + 1] - R[k]).max() > jump:
                q = np.zeros(3); q[i] = (t[k] + t[k + 1]) / 2; q[j] = 1 - q[i]
                found.append(dict(case=case_name(norm, k1, k2), edge=name, f_ALLC=q[0], f_ALLD=q[1], f_DISC=q[2],
                                  repelling=bool(d[k] < 0 < d[k + 1]),
                                  reputation_jump=float(np.abs(R[k + 1] - R[k]).max())))
    return found


def prepare_replicator(recompute=False):
    """Basins, refined boundaries and edge reversals of the eight conditions. With recompute=False the
    files in data/ are used (no C engine needed); recompute=True rebuilds them (about 10 min)."""
    t0 = time.time()
    rows, area = [], {}
    for norm, k1, k2 in CONDITIONS:
        lat, final = basin_map(norm, k1, k2, recompute)
        refined_boundary(norm, k1, k2, recompute)
        area[case_name(norm, k1, k2)] = float(np.mean(final[:, 6] >= COOP_CUT))
        if recompute:
            rows += edge_reversals(norm, k1, k2)
        print(f"{norm} ({k1},{k2}) ready ({time.time() - t0:.0f} s)", flush=True)
    if recompute:
        pd.DataFrame(rows, columns=["case", "edge", "f_ALLC", "f_ALLD", "f_DISC", "repelling",
                                    "reputation_jump"]).to_csv(DATA / "edge_reversals.csv", index=False)
    return pd.Series(area, name="lattice fraction in the cooperative basin")


def load_equilibria():
    return pd.read_csv(DATA / "equilibria.csv")


def check_equilibria():
    """Replicator residual max_i |f_i (Pi_i - mean Pi)| at every saved equilibrium, with the engine's
    all-good reputations, and the largest difference from the saved reputations."""
    irsim = _irsim()
    eq = load_equilibria()
    out = []
    for (norm, k1, k2) in CONDITIONS:
        e = eq[eq["case"] == case_name(norm, k1, k2)]
        f = e[["f_ALLC", "f_ALLD", "f_DISC"]].to_numpy(float)
        R, _ = irsim.reputations(engine_params(norm, k1, k2), f)
        P = payoffs(f, R)
        resid = np.abs(f * (P - (f * P).sum(1, keepdims=True))).max(1)
        dr = np.abs(R - e[["r_ALLC", "r_ALLD", "r_DISC"]].to_numpy(float)).max(1)
        out.append(e[["case", "location", "f_ALLC", "f_ALLD", "f_DISC", "marker_filled"]].assign(
            replicator_residual=resid, reputation_difference=dr))
    return pd.concat(out, ignore_index=True)


def replicator_outcome(norm, k1, k2, f0):
    """Outcome ('cooperative'/'defective') and final engine state of the replicator dynamics from f0."""
    res, _ = _irsim().run(engine_params(norm, k1, k2), np.atleast_2d(np.asarray(f0, float)), dt=BASIN_DT)
    return np.where(res[0][:, 6] >= COOP_CUT, "cooperative", "defective"), res[0]


# ----------------------------------------------------------------------------
# Representative starting points (shared by the two depth pairs of a norm)
# ----------------------------------------------------------------------------
def _kmeans(P, k, iters=200):
    Cn = [P[np.argmin(np.linalg.norm(P - P.mean(0), axis=1))]]
    while len(Cn) < k:
        d = np.min([np.linalg.norm(P - c, axis=1) for c in Cn], axis=0)
        Cn.append(P[np.argmax(d)])
    Cn = np.array(Cn)
    for _ in range(iters):
        lab = np.argmin(((P[:, None, :] - Cn[None]) ** 2).sum(-1), 1)
        Cn = np.array([P[lab == j].mean(0) if np.any(lab == j) else Cn[j] for j in range(k)])
    return Cn


def choose_starts(norm, total=9, margin=0.06, edge_min=0.05, min_sep=0.06):
    """Starting points representing every outcome class of the two depth pairs of `norm` (basins of
    basin_map): cooperative under both, only under the selected pair, defective under both. Slots in
    proportion to class area (>= 1 for >= 3% of the simplex, >= 2 for >= 10%); candidates are lattice
    points whose neighbours within `margin` share their class and whose frequencies are >= `edge_min`;
    the starts are the candidates closest to the k-means centres of each class. A class covering >= 8%
    without a candidate is searched again with smaller margins."""
    lat, fa = basin_map(norm, 1, 1)
    _, fs = basin_map(norm, *SELECTED[norm])
    a, s = fa[:, 6] >= COOP_CUT, fs[:, 6] >= COOP_CUT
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


def get_starts(recompute=False):
    path = DATA / "starts.json"
    if recompute or not path.is_file():
        path.write_text(json.dumps({n: choose_starts(n) for n in NORMS}, indent=1))
    return json.loads(path.read_text())


# ----------------------------------------------------------------------------
# Agent-based runs
# ----------------------------------------------------------------------------
def counts(f, N):
    """(ALLC, ALLD, DISC) frequencies -> integer counts summing to N."""
    n_c, n_d = round(f[0] * N), round(f[1] * N)
    return (n_c, n_d, N - n_c - n_d)


def folder(norm, k1, k2, N=N_POP):
    d = RESULTS / f"{norm}_k1-{k1}_k2-{k2}_N-{N}"
    d.mkdir(parents=True, exist_ok=True)
    return d


def run(norm, k1, k2, starts, replicates=3, N=N_POP, beta=BETA, max_updates=2_000_000,
        burnin_sweeps=100, sample_sweeps=300, base_seed=20261209, verbose=True):
    """Simulate `replicates` runs from every start; writes trajectories.csv, trajectory_summary.csv,
    composition_payoffs.csv and config.json into results/<condition>/ and returns the summary."""
    model = E.ReputationModel(norm, k1, k2, ALPHA, BETA_INERTIA, N=N, b=B, c=C, e1=E1, e2=E2,
                              burnin_sweeps=burnin_sweeps, sample_sweeps=sample_sweeps, base_seed=20261208)
    out = folder(norm, k1, k2, N)
    rows, summ = [], []
    t0 = time.time()
    for a, s in enumerate(starts, 1):
        n0 = counts((s["f_ALLC"], s["f_ALLD"], s["f_DISC"]), N)
        for r in range(replicates):
            path, why = E.evolve(model, n0, omega=beta, rule="fermi", stop_when_alld_extinct=False,
                                 stop_at_edge=True, max_updates=max_updates, seed=base_seed + 1000 * a + r)
            rows += [(a, r, t, nc, nd, nz) for t, nc, nd, nz in path]
            end = path[-1, 1:]
            summ.append(dict(init=a, replicate=r, kind=s["kind"], start_ALLC=n0[0], start_ALLD=n0[1],
                             start_DISC=n0[2], end_ALLC=end[0], end_ALLD=end[1], end_DISC=end[2],
                             updates=int(path[-1, 0]), stop=why))
            if verbose:
                print(f"[{norm} ({k1},{k2})] start {a} run {r}: {tuple(int(x) for x in n0)} -> "
                      f"{tuple(int(x) for x in end)} ({why}; {time.time() - t0:.0f} s, "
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
    pd.DataFrame([dict(n_ALLC=n[0], n_ALLD=n[1], n_DISC=n[2], pi_ALLC=p[0], pi_ALLD=p[1], pi_DISC=p[2],
                       r_ALLC=q[0], r_ALLD=q[1], r_DISC=q[2]) for n, (p, q) in model.cache.items()]
                 ).sort_values(["n_ALLC", "n_ALLD"]).to_csv(out / "composition_payoffs.csv", index=False)
    cfg = dict(norm=norm, k1=k1, k2=k2, alpha=ALPHA, beta_readout=BETA_INERTIA, N=N, e1=E1, e2=E2, b=B, c=C,
               update_rule="pairwise imitation, Fermi rule on per-interaction payoffs", selection_strength=beta,
               stop="first extinction (edge reached) or fixation; edge continued by the deterministic replicator flow",
               replicates=replicates, max_updates=max_updates, burnin_sweeps=burnin_sweeps,
               sample_sweeps=sample_sweeps, base_seed=base_seed, starts=starts)
    (out / "config.json").write_text(json.dumps(cfg, indent=1))
    return summ


def simulate_intended(norm, k1, k2, f_allc=0.0, N=N_POP, replicates=10, burnin_sweeps=300, sample_sweeps=1000,
                      base_seed=20261208):
    """Intended cooperation at an ALLC-DISC composition from the agent-based reputation layer only.

    Each replicate simulates the private records of N individuals from all-good, discards burnin_sweeps and
    averages over sample_sweeps. Two read-outs per sweep:
      from payoffs: mean payoff = (b - c)(1 - e1) * intended cooperation, so I = mean payoff / ((b - c)(1 - e1));
      from images:  I = x_ALLC + x_DISC * (mean image of a target held by a DISC observer, observer included).
    """
    n = np.array([round(f_allc * N), 0, 0]); n[2] = N - n[0]
    m = E.ReputationModel(norm, k1, k2, ALPHA, BETA_INERTIA, N=N, b=B, c=C, e1=E1, e2=E2,
                          burnin_sweeps=burnin_sweeps, sample_sweeps=sample_sweeps, base_seed=base_seed)
    x = n / N
    rows = []
    for r in range(replicates):
        pay, rep = m.simulate(tuple(n), replicate=r)
        pbar = np.nansum(np.where(x > 0, x * pay, 0.0), axis=1)
        img = np.nansum(np.where(x > 0, x * rep, 0.0), axis=1)
        rows.append(dict(replicate=r, n_ALLC=int(n[0]), n_DISC=int(n[2]),
                         intended_from_payoffs=float(np.mean(pbar) / ((m.b - m.c) * (1 - m.e1))),
                         intended_from_images=float(x[0] + x[2] * np.mean(img))))
    return pd.DataFrame(rows)


def intended_at_equilibria(norm, k1, k2, sizes=(50, 100, 200), verbose=True):
    """simulate_intended at every stable cooperative equilibrium of the condition (10 replicates at
    N = 100, 5 otherwise); saved as results/<condition>/intended_cooperation.csv."""
    eq = load_equilibria()
    stable = eq[(eq.case == case_name(norm, k1, k2)) & eq.marker_filled & (eq.intended_cooperation > .5)]
    rows = []
    for _, e in stable.iterrows():
        for n_pop in sizes:
            t0 = time.time()
            d = simulate_intended(norm, k1, k2, f_allc=e.f_ALLC, N=n_pop, replicates=10 if n_pop == 100 else 5)
            d["N"], d["f_ALLC_equilibrium"], d["meanfield"] = n_pop, e.f_ALLC, e.intended_cooperation
            rows.append(d)
            if verbose:
                print(f"{norm} ({k1},{k2}) N = {n_pop:3d}, (ALLC, DISC) = ({d.n_ALLC[0]}, {d.n_DISC[0]}): "
                      f"I = {d.intended_from_payoffs.mean():.6f} (payoffs), {d.intended_from_images.mean():.6f} "
                      f"(images); mean field {e.intended_cooperation:.6f} [{time.time() - t0:.0f} s]", flush=True)
    d = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()
    d.to_csv(folder(norm, k1, k2) / "intended_cooperation.csv", index=False)
    return d


# ----------------------------------------------------------------------------
# Figures
# ----------------------------------------------------------------------------
ROW = {"one_step": dict(col="#0077BB", shade="#D6E6F2"), "multi_step": dict(col="#D55E00", shade="#F8DFCF")}
GREY = "#7a7a7a"
H = np.sqrt(3) / 2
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


def labels_for(norm, k1, k2, N=N_POP):
    """{f_ALLC of the stable cooperative state: simulated intended cooperation (mean over replicates)}."""
    path = folder(norm, k1, k2, N) / "intended_cooperation.csv"
    if not path.is_file() or path.stat().st_size < 5:
        return None
    d = pd.read_csv(path)
    d = d[d.N == N]
    return {float(f): float(g.intended_from_payoffs.mean()) for f, g in d.groupby("f_ALLC_equilibrium")} or None


def draw_basin(ax, norm, k1, k2):
    coop, edges, points = refined_boundary(norm, k1, k2)
    lat, _ = basin_map(norm, k1, k2)
    BS.draw_basin(ax, lat, coop, LATTICE_M, edges, points, ROW[regime(k1, k2)]["shade"], zorder=0)


def draw_panel(ax, norm, k1, k2, N=N_POP, labels=None, runs=True):
    """One simplex: cooperative basin, simulated runs (coloured by the outcome after the deterministic edge
    dynamics), starts (x), equilibria and edge reversals (filled stable, open unstable). runs=False draws
    the replicator side only. labels: optional {f_ALLC: intended cooperation} at the stable state."""
    from matplotlib.patches import Circle
    reg = regime(k1, k2)
    case = case_name(norm, k1, k2)
    col = ROW[reg]["col"]
    draw_basin(ax, norm, k1, k2)
    fd = RESULTS / f"{norm}_k1-{k1}_k2-{k2}_N-{N}"
    if runs and (fd / "trajectory_summary.csv").is_file():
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
    eq = load_equilibria()
    eq = eq[eq["case"] == case]
    rv = pd.read_csv(DATA / "edge_reversals.csv")
    rv = rv[rv["case"] == case].assign(marker_filled=lambda d: ~d["repelling"].astype(bool))
    for _, e in pd.concat([eq[["f_ALLC", "f_ALLD", "f_DISC", "marker_filled"]],
                           rv[["f_ALLC", "f_ALLD", "f_DISC", "marker_filled"]]]).iterrows():
        p0 = xy([e["f_ALLC"], e["f_ALLD"], e["f_DISC"]])
        ax.add_patch(Circle((p0[0][0], p0[1][0]), radius=.019, facecolor=col if bool(e["marker_filled"]) else "white",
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


def save_panel(norm, k1, k2, N=N_POP, show_labels=True, formats=("pdf", "svg", "png")):
    """Single panel of one condition: results/<condition>/panel.* and results/figures/panel_<norm>_<k1><k2>.*"""
    import matplotlib.pyplot as plt
    plt.rcParams.update(STYLE)
    fig, ax = plt.subplots(figsize=PANEL)
    draw_panel(ax, norm, k1, k2, N=N, labels=labels_for(norm, k1, k2, N) if show_labels else None)
    FIGURES.mkdir(parents=True, exist_ok=True)
    for ext in formats:
        for path in (folder(norm, k1, k2, N) / f"panel.{ext}", FIGURES / f"panel_{norm}_{k1}{k2}.{ext}"):
            fig.savefig(path, bbox_inches="tight", pad_inches=.08, facecolor="white")
    return fig


def figure_all(N=N_POP, show_labels=True, formats=("pdf", "svg", "png")):
    """2 x 4 figure (rows: (1,1), selected depths; columns SC, SH, SJ, SS), Fig. 3 panel size and fonts,
    saved as results/figures/figure_simplex_abm.*. Conditions without runs show the replicator side only."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    plt.rcParams.update(STYLE)
    fig, axes = plt.subplots(2, 4, figsize=(4 * PANEL[0], 2 * PANEL[1] + 12 * MM))
    for c, norm in enumerate(NORMS):
        for r, (k1, k2) in enumerate([(1, 1), SELECTED[norm]]):
            ax = axes[r, c]
            draw_panel(ax, norm, k1, k2, N=N, labels=labels_for(norm, k1, k2, N) if show_labels else None)
            if r == 0:
                ax.set_title(NAMES[norm], fontsize=8, pad=6)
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
    FIGURES.mkdir(parents=True, exist_ok=True)
    for ext in formats:
        fig.savefig(FIGURES / f"figure_simplex_abm.{ext}", bbox_inches="tight", pad_inches=.08, facecolor="white")
    return fig

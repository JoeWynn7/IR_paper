"""Phase portraits of the strategy dynamics (Fig. 3 analogue) for both updating rules.

For one architecture and rule this computes
  * the replicator field on the rectangular grid of the verified Figure 3 notebook (84 x 74 points inside the simplex),
    with reputations relaxed from all-good at every composition (residual <= 1e-12);
  * equilibria on the vertices and edges (zeros of payoff differences along each edge, refined by Brent's method) and a
    search for interior equilibria (cells of a triangular mesh in which both payoff differences change sign, refined
    by a damped Newton iteration and accepted only with a strategy residual below 1e-9);
  * the cooperative basin: trajectories of the verified engine (lattice M = 120, midpoint rule, stopping rule of the
    main model) from every interior node of a triangular lattice with L subdivisions; a start is cooperative if its
    long-run realized cooperation is at least 0.01 (analysis.COOPERATIVE_CUT).
Usage: python simplex_rules.py <norm> <k1> <k2> <rule> [L]   ->  ../data/q2/simplex_<rule>_<norm>_<k1>_<k2>.npz
"""
import os, sys, json
import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import irsim_rules as E

OUT = os.path.join(HERE, '..', 'data', 'q2')
SQRT3 = np.sqrt(3.0)
HEIGHT = SQRT3 / 2
E1 = E2 = 0.02


def grid_frequencies(nx=84, ny=74):
    x = np.linspace(0.0, 1.0, nx)
    y = np.linspace(0.0, HEIGHT, ny)
    xx, yy = np.meshgrid(x, y)
    f_r = 2.0 * yy / SQRT3
    f_c = xx - yy / SQRT3
    f_d = 1.0 - xx - yy / SQRT3
    inside = (f_c >= -1e-12) & (f_d >= -1e-12) & (f_r >= -1e-12)
    F = np.clip(np.column_stack((f_c[inside], f_d[inside], f_r[inside])), 0, 1)
    F /= F.sum(1, keepdims=True)
    return x, y, inside, F


def payoffs(p, F, b=5.0, c=1.0):
    R, res = E.reputations(p, F)
    fc, fd, fr = F.T
    rc, rd, rr = R.T
    g = fc * rc + fd * rd + fr * rr
    s = 1 - E1
    P = np.column_stack((s * (b * (fc + fr * rc) - c), s * b * (fc + fr * rd), s * (b * (fc + fr * rr) - c * g)))
    return P, R, res


def replicator(p, F):
    P, R, res = payoffs(p, F)
    Pm = (F * P).sum(1)
    return F * (P - Pm[:, None]), P, R, res


EDGES = {'ALLC-DISC': (0, 2, 1), 'ALLD-DISC': (1, 2, 0), 'ALLC-ALLD': (0, 1, 2)}


def edge_point(edge, t):
    i, j, k = EDGES[edge]
    f = np.zeros(3)
    f[i], f[j] = t, 1 - t
    return f


def equilibria(p, n_edge=1001):
    out = []
    P, R, _ = payoffs(p, np.eye(3))
    for J, name in enumerate(['ALLC', 'ALLD', 'DISC']):
        eig = np.delete(P[J] - P[J, J], J)
        rho = [1.0, 0.0, R[J, 2]][J]          # intended cooperation at the vertex
        out.append(dict(kind='vertex', location=name, f=np.eye(3)[J].tolist(), eigenvalues=eig.tolist(),
                        stable=bool(np.all(eig < -1e-7)), rho_int=float(rho)))
    for edge, (i, j, k) in EDGES.items():
        ts = np.linspace(1e-5, 1 - 1e-5, n_edge)
        F = np.array([edge_point(edge, t) for t in ts])
        P, R, _ = payoffs(p, F)
        dif = P[:, i] - P[:, j]
        if np.nanmax(np.abs(dif)) < 1e-8:
            continue
        sel = lambda t: float(np.diff(payoffs(p, edge_point(edge, t)[None])[0][0, [j, i]])[0])
        for q in np.flatnonzero(np.sign(dif[:-1]) * np.sign(dif[1:]) < 0):
            t0 = brentq(sel, ts[q], ts[q + 1], xtol=1e-12)
            f = edge_point(edge, t0)
            Pf, Rf, _ = payoffs(p, f[None])
            # continuity check: a sign change across a fold of the reputation branch is not an equilibrium
            if abs(Pf[0, i] - Pf[0, j]) > 1e-7:
                continue
            h = min(1e-5, 0.2 * t0, 0.2 * (1 - t0))
            dsel = (sel(t0 + h) - sel(t0 - h)) / (2 * h)
            tangent = t0 * (1 - t0) * dsel
            pres = [i, j]
            Pm = (f[pres] * Pf[0, pres]).sum()
            transverse = Pf[0, k] - Pm
            g = (f * Rf[0]).sum()
            out.append(dict(kind='edge', location=edge, f=f.tolist(), eigenvalues=[float(tangent), float(transverse)],
                            stable=bool(tangent < -1e-7 and transverse < -1e-7), edge_stable=bool(tangent < -1e-7),
                            rho_int=float(f[0] + f[2] * g)))
    # interior equilibria
    L = 120
    nodes = np.array([(i / L, j / L, 1 - (i + j) / L) for i in range(1, L) for j in range(1, L - i)])
    P, R, _ = payoffs(p, nodes)
    a, b = P[:, 0] - P[:, 2], P[:, 1] - P[:, 2]
    idx = {(int(round(n[0] * L)), int(round(n[1] * L))): q for q, n in enumerate(nodes)}
    cand = []
    for (i, j), q in idx.items():
        for tri in (((i, j), (i + 1, j), (i, j + 1)), ((i + 1, j), (i, j + 1), (i + 1, j + 1))):
            if all(t in idx for t in tri):
                qs = [idx[t] for t in tri]
                if (np.ptp(np.sign(a[qs])) > 0) and (np.ptp(np.sign(b[qs])) > 0):
                    cand.append(nodes[qs].mean(0))
    for x in cand:
        f = x.copy()
        for _ in range(60):
            Fd, Pd, _, _ = replicator(p, f[None])
            r0 = Fd[0]
            if np.max(np.abs(r0)) < 1e-12:
                break
            J = np.zeros((2, 2))
            h = 1e-6
            for c_ in range(2):
                e = np.zeros(3); e[c_] = h; e[2] = -h
                J[:, c_] = (replicator(p, (f + e)[None])[0][0, :2] - replicator(p, (f - e)[None])[0][0, :2]) / (2 * h)
            try:
                step = np.linalg.solve(J, -r0[:2])
            except np.linalg.LinAlgError:
                break
            step = np.clip(step, -0.02, 0.02)
            f = f + np.r_[step, -step.sum()]
            if np.any(f <= 0) or np.any(f >= 1):
                break
        Fd, Pd, Rd, _ = replicator(p, f[None])
        if np.all(f > 1e-6) and np.max(np.abs(Fd)) < 1e-9 and not any(np.allclose(f, o['f'], atol=1e-5) for o in out):
            ev = np.linalg.eigvals(J)
            g = (f * Rd[0]).sum()
            out.append(dict(kind='interior', location='interior', f=f.tolist(), eigenvalues=[complex(z).real for z in ev],
                            stable=bool(np.all(ev.real < -1e-7)), rho_int=float(f[0] + f[2] * g)))
    return out


def edge_folds(p, n=2001, jump=0.05):
    """Points on the edges at which the all-good-relaxed reputation branch jumps (fold of the selected branch);
    the replicator field is discontinuous there. Located by bisection to 1e-10 in the edge coordinate."""
    out = []
    for edge in EDGES:
        ts = np.linspace(0, 1, n)
        F = np.array([edge_point(edge, t) for t in ts])
        R, _ = E.reputations(p, F)
        for q in np.flatnonzero(np.abs(np.diff(R, axis=0)).max(1) > jump):
            lo, hi = ts[q], ts[q + 1]
            Rlo = E.reputations(p, edge_point(edge, lo)[None])[0][0]
            while hi - lo > 1e-10:
                mid = 0.5 * (lo + hi)
                Rm = E.reputations(p, edge_point(edge, mid)[None])[0][0]
                if np.abs(Rm - Rlo).max() < jump:
                    lo = mid
                else:
                    hi = mid
            Rhi = E.reputations(p, edge_point(edge, hi)[None])[0][0]
            out.append(dict(edge=edge, f=edge_point(edge, 0.5 * (lo + hi)).tolist(), r_before=Rlo.tolist(),
                            r_after=Rhi.tolist()))
    return out


def basin(p, L=60):
    starts = np.array([(i / L, j / L, 1 - (i + j) / L) for i in range(1, L) for j in range(1, L - i)])
    o, info = E.run(p, starts)
    o = o[0]
    rho = (1 - E1) * o[:, 6]
    return starts, o[:, :3], rho


if __name__ == '__main__':
    norm, k1, k2, rule = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    L = int(sys.argv[5]) if len(sys.argv) > 5 else 60
    alpha = float(os.environ.get('ALPHA', 1.0))
    os.makedirs(OUT, exist_ok=True)
    p = E.params(norm, k1, k2, alpha, 1.0, E1, E2, 5.0, 1.0, rule=rule)
    x, y, inside, F = grid_frequencies()
    rhs, P, R, res = replicator(p, F)
    eq = equilibria(p)
    folds = edge_folds(p)
    starts, final, rho = basin(p, L)
    halton = E.halton_shifted(512, 2026)
    oh, _ = E.run(p, halton)
    rho_h = (1 - E1) * oh[0][:, 6]
    tag = f'{rule}_{norm}_{k1}_{k2}' + ('' if alpha == 1.0 else f'_a{alpha:g}')
    np.savez_compressed(os.path.join(OUT, f'simplex_{tag}.npz'), x=x, y=y, inside=inside, frequencies=F, rhs=rhs,
                        reputations=R, reputation_residual=res, starts=starts, final=final, rho=rho,
                        halton_rho=rho_h, equilibria=json.dumps(eq), edge_folds=json.dumps(folds))
    print(tag, 'max residual %.1e' % res.max(), 'basin(lattice) %.3f' % (rho >= 0.01).mean(),
          'basin(halton) %.3f mean coop %.4f' % ((rho_h >= 0.01).mean(), rho_h.mean()))
    for fo in folds:
        print('   fold on', fo['edge'], np.round(fo['f'], 4), 'r_DISC %.3f -> %.3f' % (fo['r_before'][2], fo['r_after'][2]))
    for e in eq:
        print('  ', e['kind'], e['location'], np.round(e['f'], 4), 'stable' if e['stable'] else 'unstable',
              'rho_int %.6f' % e['rho_int'], np.round(e['eigenvalues'], 4))

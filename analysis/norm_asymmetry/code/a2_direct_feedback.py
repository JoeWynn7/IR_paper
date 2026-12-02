"""Analysis 2: direct effects of inertia on a given stream of assessments versus indirect (feedback)
effects through the population reputations.

For an architecture change (k1,k2) -> (k1',k2') at fixed strategy composition f:
  direct_I   = R'(u_I*) - r_I*          (new map, inputs frozen at the old stationary state)
  total_I    = r_I** - r_I*             (new self-consistent stationary state, all-good relaxation)
  feedback_I = total_I - direct_I = R'(u_I**) - R'(u_I*)
The separation change Delta(Dr) = 1/2 (d_ALLC + d_DISC) - d_ALLD is attributed to protection of
cooperative strategies (first term) and exclusion of defectors (second term).

Linear response (Supplementary analysis): at a stationary state r* = R(u(r*)), a small change dR of the
map gives  dr = (I - D J)^(-1) dR(u*),  D = diag R'(u_I*),  J_IJ = du_I/dr_J.

Outputs (../data): a2_increments.csv, a2_sweeps.csv, a2_linear_response.csv
"""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import nalib as L
DATA = os.path.join(HERE, '..', 'data')


def st(p, q, k1, k2, f=L.EQUAL):
    R, _ = L.stationary(p, q, k1, k2, f[None, :])
    return R[0]


def change(p, q, base, new, f=L.EQUAL):
    A = L.assessment(p, q)
    rb = st(p, q, *base, f=f); ub = L.inputs(rb, f, A)
    rn = st(p, q, *new, f=f); un = L.inputs(rn, f, A)
    direct = L.Rmap(ub, *new) - rb
    total = rn - rb
    return rb, rn, ub, un, direct, total


def jacobian(rep, f, A):
    """J_IJ = du_I/dr_J (rows/cols ordered ALLC, ALLD, DISC) and its three scalar ingredients."""
    PhiCp = A[0] - A[1]
    PhiDp = A[2] - A[3]
    uRp = 2 * rep * A[0] + (1 - 2 * rep) * (A[1] + A[2]) - 2 * (1 - rep) * A[3]
    J = np.vstack([f * PhiCp, f * PhiDp, f * uRp])
    return J, PhiCp, PhiDp, uRp


def sep(d):
    return 0.5 * (d[0] + d[2]) - d[1]


def main():
    norms = [(n, *L.NORMS[n]) for n in L.NORM_ORDER] + [('interp_q1', float(p), 1.0) for p in np.round(np.linspace(0, 1, 21), 4)]
    rows = []
    for name, p, q in norms:
        for K in range(0, 8):
            for k1 in range(K + 1):
                base = (k1, K - k1)
                for kind, new in (('W', (k1 + 1, K - k1)), ('S', (k1, K - k1 + 1))):
                    rb, rn, ub, un, d, t = change(p, q, base, new)
                    rows.append(dict(norm=name, p=p, q=q, k1=base[0], k2=base[1], K=K, step=kind,
                                     k1_new=new[0], k2_new=new[1],
                                     r_ALLC=rb[0], r_ALLD=rb[1], r_DISC=rb[2],
                                     rnew_ALLC=rn[0], rnew_ALLD=rn[1], rnew_DISC=rn[2],
                                     u_ALLC=ub[0], u_ALLD=ub[1], u_DISC=ub[2],
                                     unew_ALLC=un[0], unew_ALLD=un[1], unew_DISC=un[2],
                                     direct_ALLC=d[0], direct_ALLD=d[1], direct_DISC=d[2],
                                     total_ALLC=t[0], total_ALLD=t[1], total_DISC=t[2],
                                     direct_sep=sep(d), total_sep=sep(t),
                                     direct_coop=0.5 * (d[0] + d[2]), direct_def=-d[1],
                                     total_coop=0.5 * (t[0] + t[2]), total_def=-t[1]))
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'a2_increments.csv'), index=False)

    # sweeps: tolerance depth k1 = 0..8 at k2 = 0 (direct reference (0,0)), strictness depth k2 = 0..8 at
    # k1 = 0 and at k1 = 1 (direct references (0,0) and (1,0))
    rows = []
    for name, p, q in norms[:4]:
        A = L.assessment(p, q)
        for path, ref, arch in (('tolerance', (0, 0), lambda k: (k, 0)),
                                ('strictness_k1_0', (0, 0), lambda k: (0, k)),
                                ('strictness_k1_1', (1, 0), lambda k: (1, k))):
            rref = st(p, q, *ref); uref = L.inputs(rref, L.EQUAL, A)
            for k in range(9):
                k1, k2 = arch(k)
                if path == 'strictness_k1_1' and False:
                    pass
                rt = st(p, q, k1, k2)
                rd = L.Rmap(uref, k1, k2)
                for s_i, s in enumerate(L.STRATS):
                    rows.append(dict(norm=name, path=path, depth=k, k1=k1, k2=k2, strategy=s,
                                     direct=rd[s_i], total=rt[s_i], reference=rref[s_i]))
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'a2_sweeps.csv'), index=False)

    # linear response at selected / one-step / instantaneous stationary states
    rows = []
    for name, p, q in norms:
        A = L.assessment(p, q)
        archs = [(0, 0), (1, 1), (2, 0), (3, 0), (1, 2), (4, 3)]
        for k1, k2 in archs:
            r = st(p, q, k1, k2)
            u = L.inputs(r, L.EQUAL, A)
            Dg = np.diag(L.dRmap(u, k1, k2) if (k1, k2) != (0, 0) else np.ones(3))
            J, PhiCp, PhiDp, uRp = jacobian(r, L.EQUAL, A)
            G = Dg @ J
            ev = np.linalg.eigvals(G)
            M = np.linalg.inv(np.eye(3) - G)
            rows.append(dict(norm=name, p=p, q=q, k1=k1, k2=k2, r_ALLC=r[0], r_ALLD=r[1], r_DISC=r[2],
                             PhiC_prime=PhiCp, PhiD_prime=PhiDp,
                             uR_prime_ALLC=uRp[0], uR_prime_ALLD=uRp[1], uR_prime_DISC=uRp[2],
                             Rp_ALLC=Dg[0, 0], Rp_ALLD=Dg[1, 1], Rp_DISC=Dg[2, 2],
                             max_re_eig=float(np.max(ev.real)),
                             **{f'M_{a}_{b}': M[i, j] for i, a in enumerate(L.STRATS) for j, b in enumerate(L.STRATS)}))
    pd.DataFrame(rows).to_csv(os.path.join(DATA, 'a2_linear_response.csv'), index=False)
    print('a2 done')


if __name__ == '__main__':
    main()

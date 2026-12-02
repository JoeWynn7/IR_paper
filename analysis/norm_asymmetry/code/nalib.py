"""Core library for the analysis of the norm-dependent direction of asymmetric reputational inertia.

The model is exactly the one of the manuscript (direct-reset inertial record, private assessment,
conditional-independence closure), with the second-order norm extended continuously:
    nu(C,G)=1, nu(D,G)=0, nu(C,B)=p, nu(D,B)=q,  p,q in [0,1].
SC=(1,0), SH=(0,0), SJ=(0,1), SS=(1,1).

All population-level quantities (stationary reputations, replicator dynamics, sampled cooperation)
are computed with the verified C engine in ../../../verified/engine (irsim.c), which takes the four
error-integrated assessment probabilities directly and therefore accepts any (p,q).
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.abspath(os.path.join(HERE, '..', '..', '..', 'verified', 'engine'))
sys.path.insert(0, ENGINE)
import irsim  # noqa: E402  (compiles irsim.c on first use)

E1 = E2 = 0.02
BC = 5.0
NORMS = {'SC': (1.0, 0.0), 'SH': (0.0, 0.0), 'SJ': (0.0, 1.0), 'SS': (1.0, 1.0)}
NORM_ORDER = ['SC', 'SH', 'SJ', 'SS']
SELECTED = {'SC': (2, 0), 'SH': (3, 0), 'SJ': (4, 3), 'SS': (1, 2)}
EQUAL = np.array([1 / 3, 1 / 3, 1 / 3])          # (ALLC, ALLD, DISC)
STRATS = ['ALLC', 'ALLD', 'DISC']


# ----------------------------------------------------------------------------- assessments
def assessment(p, q, e1=E1, e2=E2):
    """Error-integrated probabilities of a positive recorded assessment, P+(A|Y).
    Returned in the engine order (CG, CB, DG, DB)."""
    eps = (1 - e1) * (1 - e2) + e1 * e2
    PCG = eps
    PCB = e2 + (1 - 2 * e2) * ((1 - e1) * p + e1 * q)
    PDG = e2
    PDB = e2 + (1 - 2 * e2) * q
    return np.array([PCG, PCB, PDG, PDB])


def phi(r, A):
    """Phi_C(r), Phi_D(r): positive-assessment probability of intended C / D when the observer
    regards the recipient as good with probability r."""
    return r * A[0] + (1 - r) * A[1], r * A[2] + (1 - r) * A[3]


def u_resident(r, A):
    """Positive-assessment probability of a DISC donor facing a recipient read good w.p. r by both
    donor and observer independently (Eq. S-resident)."""
    return r * r * A[0] + r * (1 - r) * (A[1] + A[2]) + (1 - r) ** 2 * A[3]


def inputs(rep, f, A):
    """Assessment probabilities (u_ALLC, u_ALLD, u_DISC) in the environment (rep, f) (Eq. S-u)."""
    rep = np.asarray(rep, float); f = np.asarray(f, float)
    rbar = f @ rep
    uC, uD = phi(rbar, A)
    uR = f @ u_resident(rep, A)
    return np.array([uC, uD, uR])


# ----------------------------------------------------------------------------- reputation map
def Rmap(u, k1, k2, a=1.0, b=1.0):
    """Stationary reputation map of the direct-reset record (Eq. S-map). Works for complex u
    (used for complex-step derivatives); no clipping is applied to complex input."""
    u = np.asarray(u)
    if not np.iscomplexobj(u):
        u = np.clip(u.astype(float), 0.0, 1.0)
    if a == 0.0 and b == 0.0:
        return u
    v = 1 - u
    Z = v ** k1 + u ** k2 - v ** k1 * u ** k2
    SW = sum((a * v) ** m for m in range(0, k1 + 1))
    SS = sum(u ** n * (1 - b ** n) for n in range(1, k2 + 1)) if k2 > 0 else 0 * u
    return (u ** (k2 + 1) * SW + v ** (k1 + 1) * SS) / Z


def dRmap(u, k1, k2, a=1.0, b=1.0, h=1e-30):
    """dR/du by complex step (exact to machine precision away from u in {0,1})."""
    u = np.asarray(u, float)
    return np.imag(Rmap(u + 1j * h, k1, k2, a, b)) / h


def logit(x):
    x = np.asarray(x, float)
    return np.log(x) - np.log1p(-x)


def logit_R_full(u, k1, k2):
    """Exact separable log-odds of the full-strength map:
    logit R(u) = k2 ln u - k1 ln v + ln(1 - v^(k1+1)) - ln(1 - u^(k2+1))."""
    u = np.asarray(u, float); v = 1 - u
    return k2 * np.log(u) - k1 * np.log(v) + np.log1p(-v ** (k1 + 1)) - np.log1p(-u ** (k2 + 1))


# ----------------------------------------------------------------------------- engine wrappers
def params(p, q, k1, k2, a=1.0, b=1.0, e1=E1, e2=E2, bc=BC):
    A = assessment(p, q, e1, e2)
    return np.array([*A, k1, k2, a, b, e1, bc, 1.0], float)


def stationary(p, q, k1, k2, F, a=1.0, b=1.0, r0=None, e1=E1, e2=E2, tol=1e-12):
    """Stationary mean-field reputations (r_ALLC, r_ALLD, r_DISC) at compositions F, relaxed from
    all-good reputations (main convention) or from r0."""
    P = params(p, q, k1, k2, a, b, e1, e2)
    R, res = irsim.reputations(P, np.atleast_2d(F), r0=r0, tol=tol)
    return R, res


def run_evolution(p, q, k1, k2, F0, a=1.0, b=1.0, bc=BC, e1=E1, e2=E2):
    """Replicator dynamics from initial compositions F0 with the verified engine and settings."""
    P = params(p, q, k1, k2, a, b, e1, e2, bc)
    out, info = irsim.run(P, F0, bs=(bc,))
    return out[0], info


def starts512():
    return irsim.halton_shifted(512, 2026)


# ----------------------------------------------------------------------------- resident analysis
def resident_roots(p, q, k1, k2, a=1.0, b=1.0, e1=E1, e2=E2, n=20001):
    """All roots of F(r) = R(u_R(r)) - r on [0,1] for a homogeneous DISC population, with stability
    under the auxiliary relaxation (F' < 0 stable)."""
    A = assessment(p, q, e1, e2)
    r = np.linspace(0, 1, n)
    F = Rmap(u_resident(r, A), k1, k2, a, b) - r
    roots = []
    s = np.sign(F)
    for i in np.where(s[:-1] * s[1:] < 0)[0]:
        lo, hi = r[i], r[i + 1]
        flo = F[i]
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            fm = Rmap(u_resident(mid, A), k1, k2, a, b) - mid
            if np.sign(fm) == np.sign(flo):
                lo, flo = mid, fm
            else:
                hi = mid
        rr = 0.5 * (lo + hi)
        h = 1e-7
        dF = (Rmap(u_resident(min(rr + h, 1), A), k1, k2, a, b) - Rmap(u_resident(max(rr - h, 0), A), k1, k2, a, b)) / (2 * h) - 1
        roots.append((rr, dF))
    for i in np.where(F == 0)[0]:
        roots.append((r[i], np.nan))
    return sorted(roots)


def resident_invasion(p, q, k1, k2, a=1.0, b=1.0, bc=BC, e1=E1, e2=E2):
    """All-good resident (relaxed from r=1 and refined) and invasion quantities of rare ALLC / ALLD."""
    A = assessment(p, q, e1, e2)
    R, _ = stationary(p, q, k1, k2, np.array([[0, 0, 1.0]]), a, b, e1=e1, e2=e2, tol=1e-13)
    rR = R[0, 2]
    # Newton polish on the scalar equation
    for _ in range(50):
        g = Rmap(u_resident(rR, A), k1, k2, a, b) - rR
        h = 1e-8
        dg = (Rmap(u_resident(min(rR + h, 1), A), k1, k2, a, b) - Rmap(u_resident(rR - h, A), k1, k2, a, b)) / (2 * h) - 1
        if abs(g) < 1e-15 or dg == 0:
            break
        rR = float(np.clip(rR - np.clip(g / dg, -1e-6, 1e-6), 0, 1))
    PhiC, PhiD = phi(rR, A)
    uR = u_resident(rR, A)
    rC = float(Rmap(PhiC, k1, k2, a, b)); rD = float(Rmap(PhiD, k1, k2, a, b))
    lamD = bc * rD - (bc - 1) * rR                 # (Pi_ALLD - Pi_R)/[c(1-e1)]
    lamC = bc * rC - 1 - (bc - 1) * rR             # (Pi_ALLC - Pi_R)/[c(1-e1)]
    RL = rR / (rR - rD) if rR > rD else np.inf
    RU = (1 - rR) / (rC - rR) if rC > rR else np.inf
    dU = (Rmap(min(uR + 1e-8, 1.0), k1, k2, a, b) - Rmap(uR - 1e-8, k1, k2, a, b)) / 2e-8
    Fp = dU * (2 * rR * A[0] + (1 - 2 * rR) * (A[1] + A[2]) - 2 * (1 - rR) * A[3]) - 1
    return dict(rR=rR, uR=uR, PhiC=PhiC, PhiD=PhiD, rC=rC, rD=rD, lamD=lamD, lamC=lamC, RL=RL, RU=RU,
                Fprime=Fp, protected=(lamD < -1e-10) and (lamC <= 1e-10))


# ----------------------------------------------------------------------------- decomposition of assessments
CAUSES = ['assessment_error', 'implementation_error',
          'help_bad', 'refuse_good_disagree', 'refuse_bad_condemned', 'refuse_bad_approved']


def misleading_sources(rep, f, p, q, e1=E1, e2=E2):
    """Exact partition of the probability of a *discrimination-undermining* recorded assessment
    (negative for ALLC/DISC, positive for ALLD) into its causes, from the full event tree.

    Causes (no error) are norm-consistent:  help_bad = helping a recipient the observer regards as bad
    is condemned (prob 1-p); refuse_good_disagree = DISC refuses a recipient it regards as bad but the
    observer regards as good (always condemned); refuse_bad_condemned = refusing a recipient the
    observer regards as bad is condemned (prob 1-q; DISC only, ALLD's are not misleading);
    refuse_bad_approved = ALLD's refusal of a recipient regarded as bad is approved (prob q).
    implementation_error = intended C fails and the realized D is condemned;
    assessment_error = the prescribed (non-misleading) assessment is reversed."""
    rep = np.asarray(rep, float); f = np.asarray(f, float)
    rbar = f @ rep
    nu = {('C', 'G'): 1.0, ('D', 'G'): 0.0, ('C', 'B'): p, ('D', 'B'): q}
    out = {}
    for s in STRATS:
        res = dict.fromkeys(CAUSES, 0.0)
        mis_positive = (s == 'ALLD')        # misleading sign: + for ALLD, - for cooperative strategies
        # enumerate (donor image X, observer image Y) and their probabilities
        cases = []
        if s == 'ALLC':
            for Y, pY in (('G', rbar), ('B', 1 - rbar)):
                cases.append(('C', None, Y, pY))
        elif s == 'ALLD':
            for Y, pY in (('G', rbar), ('B', 1 - rbar)):
                cases.append(('D', None, Y, pY))
        else:
            hGG = f @ (rep ** 2); hGB = f @ (rep * (1 - rep)); hBB = f @ ((1 - rep) ** 2)
            cases = [('C', 'G', 'G', hGG), ('C', 'G', 'B', hGB), ('D', 'B', 'G', hGB), ('D', 'B', 'B', hBB)]
        for intended, X, Y, pc in cases:
            realized = [('C', 1 - e1, False), ('D', e1, True)] if intended == 'C' else [('D', 1.0, False)]
            for a, pa, impl_err in realized:
                ppos = nu[(a, Y)]
                for flip, pf in ((False, 1 - e2), (True, e2)):
                    # probability that the recorded assessment is misleading
                    rec_pos = (1 - ppos) if flip else ppos
                    pm = rec_pos if mis_positive else 1 - rec_pos
                    w = pc * pa * pf * pm
                    if w == 0:
                        continue
                    if flip:
                        res['assessment_error'] += w
                    elif impl_err:
                        res['implementation_error'] += w
                    elif s == 'ALLD':
                        res['refuse_bad_approved'] += w          # only Y=B with q>0 is misleading
                    elif a == 'C':
                        res['help_bad'] += w                    # Y=B, prob 1-p
                    elif Y == 'G':
                        res['refuse_good_disagree'] += w        # DISC refuses (X=B) a recipient Y=G
                    else:
                        res['refuse_bad_condemned'] += w        # DISC refuses (X=B), Y=B, prob 1-q
        res['total'] = sum(res[c] for c in CAUSES)
        out[s] = res
    return out


def diagnosticity(u):
    """Likelihood-ratio diagnosticity of positive and negative assessments for cooperative strategies
    (ALLC, DISC and their equal-weight pool) versus ALLD, given u = (u_ALLC, u_ALLD, u_DISC)."""
    uC, uD, uR = u
    out = {}
    for name, uc in (('ALLC', uC), ('DISC', uR), ('coop', 0.5 * (uC + uR))):
        LRp = uc / uD                     # P(+|coop) / P(+|ALLD)
        LRm = (1 - uD) / (1 - uc)         # P(-|ALLD) / P(-|coop)
        out[name] = dict(LRp=LRp, LRm=LRm, Dp=np.log(LRp), Dm=np.log(LRm),
                         Ep=uD, Em=1 - uc,
                         lam_p=-np.log(uD), lam_m=-np.log(1 - uc))
    return out


def separation(rep):
    return 0.5 * (rep[..., 0] + rep[..., 2]) - rep[..., 1]


def allocations(K):
    return [(k1, K - k1) for k1 in range(K + 1)]

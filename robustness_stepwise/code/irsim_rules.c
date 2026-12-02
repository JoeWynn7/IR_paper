/*
 * irsim_rules.c -- copy of the verified engine ../../verified/engine/irsim.c with one addition: a switch
 * between the two reputation-updating rules of the inertial record.
 *     rule = 0 : direct reset (main model; code path identical to the verified engine)
 *     rule = 1 : stepwise updating (Supplementary Section 2.4): a supporting assessment moves the record one
 *                step back along its path; the stationary response is Eq. S30.
 * Nothing else differs from the verified engine (relaxation, lattice, replicator dynamics, stopping rule).
 *
 * Reputation convention: at every strategy composition f -- i.e. at every evaluation of the
 * replicator field, including the midpoint of each integration step -- the reputations
 * (r_ALLC, r_ALLD, r_DISC) are obtained by relaxing the auxiliary flow
 *     dr_I/dtau = R(phi_I(r, f)) - r_I
 * from the same fixed initial state r = (r_init, r_init, r_init). Nothing is carried over from
 * the previous step. Main model: r_init = 1 (all good). Robustness analysis (Extended Data
 * Fig. 2e): r_init = 0 (all bad), with the identical procedure.
 *
 * Evaluation of this reputation map is exact at lattice nodes and, inside lattice
 * cells, linearly interpolated only where the map is smooth. In every cell whose node values
 * differ by more than a threshold (cells cut by a fold of the reputation branch, or by a steep
 * transition), the map is evaluated exactly at the requested composition. The replicator
 * field is therefore never interpolated across a discontinuity of the reputation branch.
 *
 * Strategy order: 0 = ALLC, 1 = ALLD, 2 = DISC.
 */
#include <math.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    double A[4];          /* positive-assessment probabilities: CG, CB, DG, DB */
    int k1, k2;           /* warning and recovery depths */
    double alpha, beta;   /* readout parameters */
    double e1, b, c;      /* implementation error, benefit, cost */
    double r_init;        /* initial state of every relaxation: 1 = all good (main model), 0 = all bad */
    int rule;             /* 0 = direct reset (main model), 1 = stepwise updating */
    double apow[64];      /* alpha^m, m = 0..k1 (stepwise rule only) */
    double bfac[64];      /* 1 - beta^n, n = 0..k2 (stepwise rule only) */
} Model;

static double clip01(double x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }

/* stationary good-readout probability of the direct-reset record for IID input u */
static double Rresp_reset(double u, const Model *m) {
    u = clip01(u);
    double v = 1.0 - u;
    if (m->alpha == 0.0 && m->beta == 0.0) return u;
    double vk1 = pow(v, m->k1), uk2 = pow(u, m->k2);
    double Z = vk1 + uk2 - vk1 * uk2;
    double w = 0, av = m->alpha * v, t = 1;
    for (int i = 1; i <= m->k1; i++) { t *= av; w += t; }
    double s = 0, un = 1, bn = 1;
    for (int n = 1; n <= m->k2; n++) { un *= u; bn *= m->beta; s += un * (1 - bn); }
    return (uk2 * u * (1 + w) + vk1 * v * s) / Z;
}

/* stationary good-readout probability of the stepwise record for IID input u (Eq. S30):
 *   A_m = u^{k2+1} sum_{j=0}^{k1-m} u^j v^{k1-j}   (m = 0..k1; W_0 = G),
 *   B_n = v^{k1+1} sum_{j=0}^{k2-n} v^j u^{k2-j}   (n = 0..k2; S_0 = B),
 *   R = [sum_m alpha^m A_m + sum_{n>=1} (1-beta^n) B_n] / [sum_m A_m + sum_n B_n].
 * All terms are non-negative, so there is no cancellation; no alpha = beta = 0 shortcut (it does not reduce to
 * instantaneous updating under this rule). */
#define MAXDEPTH 62
static double Rresp_step(double u, const Model *m) {
    u = clip01(u);
    double v = 1.0 - u;
    int k1 = m->k1, k2 = m->k2, K = k1 + k2;
    double up[MAXDEPTH + 3], vp[MAXDEPTH + 3];
    up[0] = vp[0] = 1.0;
    for (int i = 1; i <= K + 1; i++) { up[i] = up[i-1] * u; vp[i] = vp[i-1] * v; }
    double good = 0.0, total = 0.0, C = 0.0;
    /* C_i = sum_{j=0}^{i} u^j v^{k1-j}; A_m = u^{k2+1} C_{k1-m} */
    for (int i = 0; i <= k1; i++) {
        C += up[i] * vp[k1 - i];
        double A = up[k2 + 1] * C;
        total += A;
        good += m->apow[k1 - i] * A;
    }
    /* D_i = sum_{j=0}^{i} v^j u^{k2-j}; B_n = v^{k1+1} D_{k2-n} */
    double D = 0.0;
    for (int i = 0; i <= k2; i++) {
        D += vp[i] * up[k2 - i];
        double Bn = vp[k1 + 1] * D;
        total += Bn;
        good += m->bfac[k2 - i] * Bn;   /* bfac[0] = 0: the state B */
    }
    return good / total;
}

static double Rresp(double u, const Model *m) {
    return m->rule == 1 ? Rresp_step(u, m) : Rresp_reset(u, m);
}

static void aux_rhs(const double *f, const double *r, double *out, const Model *m) {
    double g = f[0]*r[0] + f[1]*r[1] + f[2]*r[2];
    double g2 = f[0]*r[0]*r[0] + f[1]*r[1]*r[1] + f[2]*r[2]*r[2];
    const double *A = m->A;
    double uc = g*A[0] + (1-g)*A[1];
    double ud = g*A[2] + (1-g)*A[3];
    double ur = g2*A[0] + (g-g2)*(A[1]+A[2]) + (1-2*g+g2)*A[3];
    out[0] = Rresp(uc, m) - r[0];
    out[1] = Rresp(ud, m) - r[1];
    out[2] = Rresp(ur, m) - r[2];
}

static double maxabs3(const double *a) {
    double x = fabs(a[0]); if (fabs(a[1]) > x) x = fabs(a[1]); if (fabs(a[2]) > x) x = fabs(a[2]); return x;
}

/* RK4 relaxation of the auxiliary flow from r (in/out). Returns final residual. */
double relax(const double *f, double *r, const Model *m, double tol, long maxsteps, double dt, long *steps_out) {
    double k1[3], k2[3], k3[3], k4[3], t[3];
    long s;
    for (s = 0; s < maxsteps; s++) {
        aux_rhs(f, r, k1, m);
        if (maxabs3(k1) <= tol) break;
        for (int i = 0; i < 3; i++) t[i] = clip01(r[i] + 0.5*dt*k1[i]);
        aux_rhs(f, t, k2, m);
        for (int i = 0; i < 3; i++) t[i] = clip01(r[i] + 0.5*dt*k2[i]);
        aux_rhs(f, t, k3, m);
        for (int i = 0; i < 3; i++) t[i] = clip01(r[i] + dt*k3[i]);
        aux_rhs(f, t, k4, m);
        for (int i = 0; i < 3; i++) r[i] = clip01(r[i] + dt*(k1[i] + 2*k2[i] + 2*k3[i] + k4[i])/6.0);
    }
    if (steps_out) *steps_out = s;
    aux_rhs(f, r, k1, m);
    return maxabs3(k1);
}

/* reputation map evaluated exactly at f: relaxation from (r_init, r_init, r_init) */
static double exact_rep(const double *f, double *r, const Model *m, double tol) {
    r[0] = r[1] = r[2] = m->r_init;
    double res = relax(f, r, m, tol, 400000, 0.25, NULL);
    if (res > tol) res = relax(f, r, m, tol, 2000000, 0.1, NULL);
    return res;
}

/* ---------- lattice ---------- */
typedef struct {
    int M; double *R; int *idx; unsigned char *flag; double thr, tol; long n_exact;
} Lattice;

static int nodeid(const Lattice *L, int i, int j) { return L->idx[i*(L->M+1) + j]; }

/* node (i,j): f_ALLC = i/M, f_ALLD = j/M, f_DISC = 1 - (i+j)/M */
int lattice_build(Lattice *L, const Model *m, int M, double thr, double tol, double *maxres) {
    L->M = M; L->thr = thr; L->tol = tol; L->n_exact = 0;
    int n = (M+1)*(M+2)/2;
    L->R = (double*)malloc(sizeof(double)*3*n);
    L->idx = (int*)malloc(sizeof(int)*(M+1)*(M+1));
    L->flag = (unsigned char*)calloc((size_t)2*M*M, 1);
    int c = 0; double mr = 0;
    for (int i = 0; i <= M; i++) for (int j = 0; j <= M; j++) {
        if (i + j <= M) {
            L->idx[i*(M+1)+j] = c;
            double f[3] = {(double)i/M, (double)j/M, 1.0 - (double)(i+j)/M};
            double res = exact_rep(f, L->R + 3*c, m, tol);
            if (res > mr) mr = res;
            c++;
        } else L->idx[i*(M+1)+j] = -1;
    }
    /* flag cells whose node values differ by more than thr in any component */
    for (int i = 0; i < M; i++) for (int j = 0; j < M - i; j++) {
        int a = nodeid(L,i,j), b = nodeid(L,i+1,j), d = nodeid(L,i,j+1);
        double spread = 0;
        for (int k = 0; k < 3; k++) {
            double lo = fmin(fmin(L->R[3*a+k], L->R[3*b+k]), L->R[3*d+k]);
            double hi = fmax(fmax(L->R[3*a+k], L->R[3*b+k]), L->R[3*d+k]);
            if (hi - lo > spread) spread = hi - lo;
        }
        L->flag[2*(i*M+j)] = spread > thr;
        if (i + j + 1 < M) {
            int e = nodeid(L,i+1,j+1);
            spread = 0;
            for (int k = 0; k < 3; k++) {
                double lo = fmin(fmin(L->R[3*b+k], L->R[3*d+k]), L->R[3*e+k]);
                double hi = fmax(fmax(L->R[3*b+k], L->R[3*d+k]), L->R[3*e+k]);
                if (hi - lo > spread) spread = hi - lo;
            }
            L->flag[2*(i*M+j)+1] = spread > thr;
        }
    }
    if (maxres) *maxres = mr;
    return n;
}

void lattice_free(Lattice *L) { free(L->R); free(L->idx); free(L->flag); }

static void rep_eval(const double *f, double *r, const Model *m, Lattice *L) {
    int M = L->M;
    double x = f[0]*M, y = f[1]*M;
    int i = (int)floor(x), j = (int)floor(y);
    if (i < 0) i = 0; if (j < 0) j = 0;
    if (i > M-1) i = M-1; if (j > M-1) j = M-1;
    while (i + j > M-1) { if (j > 0) j--; else i--; }
    double u = x - i, v = y - j;
    int upper = (u + v > 1.0) && (i + j + 1 < M);
    if (u + v > 1.0 && !(i + j + 1 < M)) { double s = u + v; u /= s; v /= s; } /* hypotenuse rounding */
    if (L->flag[2*(i*M+j) + upper]) { exact_rep(f, r, m, L->tol); L->n_exact++; return; }
    if (!upper) {
        int a = nodeid(L,i,j), b = nodeid(L,i+1,j), d = nodeid(L,i,j+1);
        for (int k = 0; k < 3; k++) r[k] = (1-u-v)*L->R[3*a+k] + u*L->R[3*b+k] + v*L->R[3*d+k];
    } else {
        int b = nodeid(L,i+1,j), d = nodeid(L,i,j+1), e = nodeid(L,i+1,j+1);
        for (int k = 0; k < 3; k++) r[k] = (u+v-1)*L->R[3*e+k] + (1-v)*L->R[3*b+k] + (1-u)*L->R[3*d+k];
    }
}

static void replicator(const double *f, const double *r, double *out, const Model *m) {
    double g = f[0]*r[0] + f[1]*r[1] + f[2]*r[2];
    double s = 1 - m->e1;
    double P0 = s*(m->b*(f[0] + f[2]*r[0]) - m->c);
    double P1 = s*m->b*(f[0] + f[2]*r[1]);
    double P2 = s*(m->b*(f[0] + f[2]*r[2]) - m->c*g);
    double Pm = f[0]*P0 + f[1]*P1 + f[2]*P2;
    out[0] = f[0]*(P0-Pm); out[1] = f[1]*(P1-Pm); out[2] = f[2]*(P2-Pm);
}

static void normalize(double *f) {
    for (int i = 0; i < 3; i++) if (f[i] < 0) f[i] = 0;
    double s = f[0]+f[1]+f[2]; f[0] /= s; f[1] /= s; f[2] /= s;
}

static double coop_int(const double *f, const double *r) {
    double g = f[0]*r[0] + f[1]*r[1] + f[2]*r[2];
    return f[0] + f[2]*g;
}

/* one explicit-midpoint step of the replicator dynamics (f in/out) */
static void midpoint_step(double *f, const Model *m, Lattice *L, double dt) {
    double r[3], k[3], fm[3], rm[3];
    rep_eval(f, r, m, L); replicator(f, r, k, m);
    for (int i = 0; i < 3; i++) fm[i] = f[i] + 0.5*dt*k[i];
    normalize(fm);
    rep_eval(fm, rm, m, L); replicator(fm, rm, k, m);
    for (int i = 0; i < 3; i++) f[i] += dt*k[i];
    normalize(f);
}

/*
 * Integrate n trajectories (midpoint rule, step dt) under the reputation map relaxed from r_init.
 * A trajectory stops when its intended cooperation changes by at most rho_tol over each of
 * `checks` consecutive chunks of `chunk` steps, or after max_chunks chunks.
 * If avg_steps > 0, integration then continues for avg_steps further steps and the intended
 * cooperation is averaged over that window (and its minimum and maximum recorded); this gives a
 * well-defined long-run value also for trajectories that keep oscillating. With avg_steps = 0 the
 * window is skipped and the average, minimum and maximum equal the final value.
 * Output per trajectory (12 values): f[3], r[3], intended cooperation, steps (before the window),
 * max|replicator|, window-averaged intended cooperation, window minimum, window maximum.
 */
long integrate(const Model *m, Lattice *L, int n, const double *F0, double dt, int chunk,
               int max_chunks, int checks, double rho_tol, long avg_steps, double *out) {
    long total_exact0 = L->n_exact;
    for (int t = 0; t < n; t++) {
        double f[3] = {F0[3*t], F0[3*t+1], F0[3*t+2]}; normalize(f);
        double r[3], k[3];
        rep_eval(f, r, m, L);
        double prev = coop_int(f, r); int stable = 0; long steps = 0;
        for (int ch = 0; ch < max_chunks; ch++) {
            for (int s = 0; s < chunk; s++) midpoint_step(f, m, L, dt);
            steps += chunk;
            rep_eval(f, r, m, L);
            double cur = coop_int(f, r);
            if (fabs(cur - prev) <= rho_tol) stable++; else stable = 0;
            prev = cur;
            if (stable >= checks) break;
        }
        double sum = 0, lo = 0, hi = 0;
        for (long s = 0; s < avg_steps; s++) {
            rep_eval(f, r, m, L);
            double cur = coop_int(f, r);
            sum += cur;
            if (s == 0 || cur < lo) lo = cur;
            if (s == 0 || cur > hi) hi = cur;
            midpoint_step(f, m, L, dt);
        }
        rep_eval(f, r, m, L); replicator(f, r, k, m);
        double *o = out + 12*t;
        o[0]=f[0]; o[1]=f[1]; o[2]=f[2]; o[3]=r[0]; o[4]=r[1]; o[5]=r[2];
        o[6]=coop_int(f, r); o[7]=(double)steps; o[8]=maxabs3(k);
        if (avg_steps > 0) { o[9]=sum/(double)avg_steps; o[10]=lo; o[11]=hi; }
        else { o[9]=o[10]=o[11]=o[6]; }
    }
    return L->n_exact - total_exact0;
}

/* ---------- flat API for ctypes ---------- */
static void set_model(Model *m, const double *p) {
    m->A[0]=p[0]; m->A[1]=p[1]; m->A[2]=p[2]; m->A[3]=p[3];
    m->k1=(int)p[4]; m->k2=(int)p[5]; m->alpha=p[6]; m->beta=p[7]; m->e1=p[8]; m->b=p[9]; m->c=p[10];
    m->r_init = 1.0;
    m->rule = (int)p[11];   /* 0 = direct reset, 1 = stepwise */
    if (m->k1 > MAXDEPTH || m->k2 > MAXDEPTH || m->k1 + m->k2 > MAXDEPTH) { m->k1 = m->k2 = -1; }
    m->apow[0] = 1.0; m->bfac[0] = 0.0;
    double a = 1.0, bb = 1.0;
    for (int i = 1; i < 64; i++) { a *= m->alpha; bb *= m->beta; m->apow[i] = a; m->bfac[i] = 1.0 - bb; }
}

/* stationary response R(u) for an array of inputs (used to cross-check the C and Python maps) */
void api_response(const double *p, int n, const double *u, double *out) {
    Model m; set_model(&m, p);
    for (int i = 0; i < n; i++) out[i] = Rresp(u[i], &m);
}

/* reputations at arbitrary compositions, exact all-good relaxation (or from r0 if r0 != NULL) */
void api_reputations(const double *p, int n, const double *F, const double *r0, double tol, double *R, double *res) {
    Model m; set_model(&m, p);
    for (int t = 0; t < n; t++) {
        double r[3];
        if (r0) { r[0]=r0[3*t]; r[1]=r0[3*t+1]; r[2]=r0[3*t+2]; res[t] = relax(F+3*t, r, &m, tol, 2000000, 0.25, NULL); }
        else res[t] = exact_rep(F+3*t, r, &m, tol);
        R[3*t]=r[0]; R[3*t+1]=r[1]; R[3*t+2]=r[2];
    }
}

/* full run: build lattice once, then integrate several (b, start-set) jobs.
   p: model params (b is overwritten per job); r_init: initial state of every reputation relaxation
   (1 = all good, main model; 0 = all bad); bs[nb]; F0[n*3]; avg_steps: averaging window after the stopping
   rule (0 = none, main model); out[nb*n*12]; info[4]. */
void api_run(const double *p, double r_init, int M, double thr, double tol, int nb, const double *bs, int n,
             const double *F0, double dt, int chunk, int max_chunks, int checks, double rho_tol, long avg_steps,
             double *out, double *info) {
    Model m; set_model(&m, p); m.r_init = r_init;
    Lattice L; double mres;
    lattice_build(&L, &m, M, thr, tol, &mres);
    long flagged = 0; for (long q = 0; q < 2L*M*M; q++) flagged += L.flag[q];
    long nex = 0;
    for (int q = 0; q < nb; q++) {
        m.b = bs[q];
        nex += integrate(&m, &L, n, F0, dt, chunk, max_chunks, checks, rho_tol, avg_steps, out + (long)12*n*q);
    }
    info[0] = mres; info[1] = (double)flagged; info[2] = (double)nex; info[3] = (double)M*M;
    lattice_free(&L);
}

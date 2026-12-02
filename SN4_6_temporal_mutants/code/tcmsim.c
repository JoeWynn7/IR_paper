/* Individual-based simulation of rare temporally correlated mutants in a DISC
 * population (Supplementary Note 4.6).
 *
 * The event algorithm is that of Supplementary Note 6 (verified Figure 2
 * engine): in each event a donor is drawn uniformly from all N individuals, a
 * recipient uniformly from the other N-1, and (mode 0, the original model) a
 * single observer uniformly from the record keepers, independently of donor and
 * recipient. Only the observer's record of the donor is updated.
 *
 * Individuals 0 .. nR-1 are DISC residents, nR .. nK-1 are O-DISC mutants
 * (record keepers and observers, as discriminators), nK .. N-1 are
 * unconditional Markov mutants (no records, never observers, like ALLC/ALLD in
 * the original engine). A Markov mutant's behavioural state advances once per
 * donation opportunity: from C it switches to D with probability a, from D to C
 * with probability b.
 *
 * mode 1 (reference observation model, a validation device, NOT the original
 * model): donations by Markov mutants are observed by every resident
 * independently with probability theta_ref; all other donations are observed
 * as in mode 0.
 *
 * Measured after burn-in, in batches:
 *   time average over events of (1/nR) sum_{resident i} sigma(L_ij) for every mutant j,
 *   and of the resident-on-resident image probability;
 *   per mutant: donations, intended C, resident assessments split by intended action;
 *   realized benefits and costs.
 */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

static uint64_t s[4];
static inline uint64_t rotl(const uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static inline uint64_t next64(void) {
    const uint64_t result = rotl(s[1] * 5, 7) * 9;
    const uint64_t t = s[1] << 17;
    s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3];
    s[2] ^= t; s[3] = rotl(s[3], 45);
    return result;
}
static inline double unif(void) { return (next64() >> 11) * 0x1.0p-53; }
static inline int64_t randint(int64_t n) { return (int64_t)(((__uint128_t)next64() * (uint64_t)n) >> 64); }
static uint64_t splitmix(uint64_t *x) {
    uint64_t z = (*x += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

/* stats layout per mutant (doubles):
 * 0 donations, 1 intended C, 2 resident assessments of intended C, 3 positive|C,
 * 4 resident assessments of intended D, 5 positive|D, 6 realized C as donor,
 * 7 recipient events with resident donor, 8 realized benefits from residents,
 * 9 number of record updates by residents
 * resident stats (doubles): 0 resident->resident donations, 1 realized among them,
 * 2 intended C among them, 3 resident assessments of residents, 4 positive among them
 */
#define NST 10

int run(int nR, int nOD, int nMK, const double *mk_a, const double *mk_b,
        const int *mk_init, const double *od_delta,
        double p, double q, double e1, double e2,
        int k1, int k2, const double *sigma,
        int mode, double theta_ref,
        int64_t burn_in, int64_t n_batches, int64_t batch_len, uint64_t seed,
        double *batch_rep,     /* (nOD + nMK) x n_batches */
        double *batch_res,     /* n_batches */
        double *stats,         /* (nOD + nMK) x NST */
        double *res_stats)     /* 5 */
{
    const int nK = nR + nOD, N = nK + nMK, nM = nOD + nMK;
    const int nS = k1 + k2 + 2, bidx = k1 + 1;
    int Tp[64], Tm[64];
    if (nS > 64) return -1;
    Tp[0] = 0; Tm[0] = k1 > 0 ? 1 : bidx;
    for (int m = 1; m <= k1; m++) { Tp[m] = 0; Tm[m] = m < k1 ? m + 1 : bidx; }
    Tp[bidx] = k2 > 0 ? bidx + 1 : 0; Tm[bidx] = bidx;
    for (int n = 1; n <= k2; n++) { int st = bidx + n; Tp[st] = n < k2 ? st + 1 : 0; Tm[st] = bidx; }

    uint64_t x = seed;
    for (int i = 0; i < 4; i++) s[i] = splitmix(&x);

    uint8_t *L = calloc((size_t)nK * N, 1);           /* all records start in G */
    double *S = malloc(sizeof(double) * N);            /* sum over resident observers */
    double *acc = calloc(nM, sizeof(double));
    int64_t *last = calloc(nM, sizeof(int64_t));
    int *state = malloc(sizeof(int) * (nMK > 0 ? nMK : 1));
    if (!L || !S || !acc || !last || !state) return -2;
    for (int j = 0; j < N; j++) S[j] = nR;             /* sigma(G) = 1 */
    double Sres = (double)nR * nR, accres = 0.0; int64_t lastres = 0;
    for (int j = 0; j < nMK; j++) state[j] = mk_init[j];
    memset(stats, 0, sizeof(double) * nM * NST);
    memset(res_stats, 0, sizeof(double) * 5);

    const int64_t total = burn_in + n_batches * batch_len;
    int measuring = 0; int64_t batch = -1, batch_start = burn_in;

    for (int64_t t = 0; t < total; t++) {
        if (t == batch_start) {                         /* batch boundary */
            if (measuring) {
                for (int m = 0; m < nM; m++) {
                    acc[m] += S[nR + m] * (double)(t - last[m]);
                    batch_rep[(int64_t)m * n_batches + batch] = acc[m] / ((double)nR * batch_len);
                    acc[m] = 0.0; last[m] = t;
                }
                accres += Sres * (double)(t - lastres);
                batch_res[batch] = accres / ((double)nR * nR * batch_len);
                accres = 0.0; lastres = t;
            } else {
                for (int m = 0; m < nM; m++) { acc[m] = 0.0; last[m] = t; }
                accres = 0.0; lastres = t;
            }
            measuring = 1; batch++; batch_start += batch_len;
        }
        int donor = (int)randint(N);
        int rec = (int)randint(N - 1); if (rec >= donor) rec++;
        int obs = (int)randint(nK);
        int intend;
        if (donor < nR) intend = unif() < sigma[L[(size_t)donor * N + rec]];
        else if (donor < nK) {
            intend = unif() < sigma[L[(size_t)donor * N + rec]];
            if (intend && unif() < od_delta[donor - nR]) intend = 0;
        } else {
            int j = donor - nK;
            if (state[j]) { if (unif() < mk_a[j]) state[j] = 0; }
            else { if (unif() < mk_b[j]) state[j] = 1; }
            intend = state[j];
        }
        int real = intend && (unif() >= e1);
        if (measuring) {
            if (donor >= nR) {
                double *st = stats + (int64_t)(donor - nR) * NST;
                st[0] += 1; st[1] += intend; st[6] += real;
            }
            if (donor < nR) {
                if (rec < nR) { res_stats[0] += 1; res_stats[1] += real; res_stats[2] += intend; }
                else { double *st = stats + (int64_t)(rec - nR) * NST; st[7] += 1; st[8] += real; }
            }
        }
        int many = (mode == 1 && donor >= nK);
        int i0 = many ? 0 : obs, i1 = many ? nR : obs + 1;
        for (int i = i0; i < i1; i++) {
            if (many && !(unif() < theta_ref)) continue;
            int Y = unif() < sigma[L[(size_t)i * N + rec]];
            double pr = real ? (Y ? 1.0 : p) : (Y ? 0.0 : q);
            int pos = unif() < pr;
            if (unif() < e2) pos = !pos;
            uint8_t *cell = L + (size_t)i * N + donor;
            int old = *cell, nw = pos ? Tp[old] : Tm[old];
            if (i < nR && measuring) {
                if (donor >= nR) {
                    double *st = stats + (int64_t)(donor - nR) * NST;
                    if (intend) { st[2] += 1; st[3] += pos; } else { st[4] += 1; st[5] += pos; }
                    st[9] += 1;
                } else { res_stats[3] += 1; res_stats[4] += pos; }
            }
            if (nw != old) {
                *cell = (uint8_t)nw;
                if (i < nR) {
                    double d = sigma[nw] - sigma[old];
                    if (d != 0.0) {
                        if (donor >= nR) {
                            int m = donor - nR;
                            if (measuring) acc[m] += S[donor] * (double)(t + 1 - last[m]);
                            last[m] = t + 1;
                        } else {
                            if (measuring) accres += Sres * (double)(t + 1 - lastres);
                            lastres = t + 1;
                            Sres += d;
                        }
                        S[donor] += d;
                    }
                }
            }
        }
    }
    /* final batch */
    int64_t t = total;
    for (int m = 0; m < nM; m++) {
        acc[m] += S[nR + m] * (double)(t - last[m]);
        batch_rep[(int64_t)m * n_batches + batch] = acc[m] / ((double)nR * batch_len);
    }
    accres += Sres * (double)(t - lastres);
    batch_res[batch] = accres / ((double)nR * nR * batch_len);
    free(L); free(S); free(acc); free(last); free(state);
    return 0;
}

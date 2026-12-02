"""ctypes wrapper of tcmsim.c (compiled on first use)."""
import ctypes
import subprocess
from pathlib import Path

import numpy as np

import tcm

HERE = Path(__file__).resolve().parent
SRC = HERE / 'tcmsim.c'
LIB = HERE / 'build' / 'libtcmsim.so'
NST = 10


def _load():
    if not LIB.exists() or LIB.stat().st_mtime < SRC.stat().st_mtime:
        LIB.parent.mkdir(exist_ok=True)
        subprocess.check_call(['cc', '-O3', '-march=native', '-std=c99', '-shared', '-fPIC',
                               str(SRC), '-o', str(LIB), '-lm'])
    lib = ctypes.CDLL(str(LIB))
    D = ctypes.POINTER(ctypes.c_double)
    I = ctypes.POINTER(ctypes.c_int)
    lib.run.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, D, D, I, D,
                        ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double,
                        ctypes.c_int, ctypes.c_int, D, ctypes.c_int, ctypes.c_double,
                        ctypes.c_int64, ctypes.c_int64, ctypes.c_int64, ctypes.c_uint64,
                        D, D, D, D]
    lib.run.restype = ctypes.c_int
    return lib


_lib = None


def _ptr(a, kind=ctypes.c_double):
    return a.ctypes.data_as(ctypes.POINTER(kind))


def simulate(norm, k1, k2, alpha, beta, n_res, markov=(), odisc=(), e1=0.02, e2=0.02,
             mode=0, theta_ref=1.0, burn_in_updates=200, n_batches=100, batch_updates=200,
             seed=1, rng=None, init_states=None):
    """Run one population.

    markov : sequence of (chi, lam) per unconditional Markov mutant (lam per donation opportunity)
    odisc  : sequence of delta per O-DISC mutant
    Times are specified in record updates per (resident observer, mutant) pair in
    mode 0, i.e. in units of N * n_keepers events, where n_keepers = n_res + len(odisc).
    """
    global _lib
    if _lib is None:
        _lib = _load()
    p, q = tcm.NORM_PARAMETERS[norm]
    _, _, sigma = tcm.record_matrices(k1, k2, alpha, beta)
    sigma = np.ascontiguousarray(sigma, float)
    rng = np.random.default_rng(seed) if rng is None else rng
    n_od, n_mk = len(odisc), len(markov)
    N = n_res + n_od + n_mk
    n_keep = n_res + n_od
    a = np.array([tcm.switching_probabilities(c, l)[0] for c, l in markov] or [0.0])
    b = np.array([tcm.switching_probabilities(c, l)[1] for c, l in markov] or [0.0])
    if init_states is None:   # behavioural state drawn from the stationary distribution
        init = np.array([int(rng.random() < c) for c, l in markov] or [0], dtype=np.int32)
    else:
        init = np.array(list(init_states) or [0], dtype=np.int32)
    delta = np.array(list(odisc) or [0.0])
    unit = N * n_keep                       # events per record update (mode 0)
    burn = int(burn_in_updates * unit)
    blen = int(batch_updates * unit)
    nm = n_od + n_mk
    brep = np.zeros(max(nm, 1) * n_batches)
    bres = np.zeros(n_batches)
    st = np.zeros(max(nm, 1) * NST)
    rst = np.zeros(5)
    code = _lib.run(n_res, n_od, n_mk, _ptr(a), _ptr(b), _ptr(init, ctypes.c_int), _ptr(delta),
                    p, q, e1, e2, k1, k2, _ptr(sigma), mode, theta_ref,
                    burn, n_batches, blen, int(rng.integers(1, 2**63)),
                    _ptr(brep), _ptr(bres), _ptr(st), _ptr(rst))
    if code != 0:
        raise RuntimeError(f'simulation failed with code {code}')
    return dict(batch_rep=brep[:nm * n_batches].reshape(nm, n_batches) if nm else None,
                batch_res=bres, stats=st[:nm * NST].reshape(nm, NST) if nm else None,
                res_stats=rst, n_keep=n_keep, N=N, events_per_update=unit,
                theta=1.0 / n_keep if mode == 0 else theta_ref)


def batch_se(x):
    x = np.asarray(x, float)
    return float(x.std(ddof=1) / np.sqrt(x.size))


def integrated_autocorr_time(x, max_lag=None):
    """Sokal's automatic windowing estimate of the integrated autocorrelation time."""
    x = np.asarray(x, float) - np.mean(x)
    n = x.size
    f = np.fft.rfft(x, 2 * n)
    acf = np.fft.irfft(f * np.conj(f))[:n]
    acf /= acf[0]
    tau = 1.0
    for m in range(1, n):
        tau = 1 + 2 * acf[1:m + 1].sum()
        if m >= 5 * tau:
            break
    return float(tau)

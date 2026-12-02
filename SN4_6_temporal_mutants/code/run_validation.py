"""Individual-based validation of the SN 4.6 theory.

Usage: python run_validation.py [set ...]   (default: all sets; 4 processes)

Sets (see README):
  V1  original model, fast mutants (alternator, iid chi=1/2, O-DISC delta=1/2), N varied
  V2  original model, persistence scaled with N (1 - lam = theta/zeta)
  V3  persistence pitfall: long and short runs of a highly persistent mutant
  V4  reference observation model (each resident observes each mutant donation w.p. theta)
  V5  Scoring (2,0), alpha=1: complete-observation counterexample and the original model
  V6  recovery of the independent-mutant theory (Lemma S1)
  V7  Simple Standing (1,2), alpha=0: persistent mutant vs iid mutant at chi close to r_R
Results: data/simulation/<set>_runs.csv (one row per mutant group per run) and, for V3,
         data/simulation/V3_series.npz.
"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

import tcm
import tcmsim as ts

OUT = Path(__file__).resolve().parents[1] / 'data' / 'simulation'
OUT.mkdir(parents=True, exist_ok=True)
BC = 5.0
EVENT_NS = 20e-9


def updates_for(target_events, n_res, n_od, n_mk):
    unit = (n_res + n_od + n_mk) * (n_res + n_od)
    return max(int(target_events / unit), 200)


def job(spec):
    """spec: dict(set, rep, norm, k1, k2, alpha, n_res, mode, theta_ref, groups, updates,
    n_batches, burn, seed, keep_series, init_states)"""
    norm, k1, k2, alpha = spec['norm'], spec['k1'], spec['k2'], spec['alpha']
    n_res, mode = spec['n_res'], spec['mode']
    groups = spec['groups']        # list of dict(label, kind, chi, lam | zeta | delta, n)
    n_od = sum(g['n'] for g in groups if g['kind'] == 'odisc')
    n_keep = n_res + n_od
    theta = 1.0 / n_keep if mode == 0 else spec['theta_ref']
    markov, odisc, owner = [], [], []
    for gi, g in enumerate(groups):
        if g['kind'] == 'odisc':
            odisc += [g['delta']] * g['n']
    for gi, g in enumerate(groups):
        if g['kind'] == 'odisc':
            owner += [gi] * g['n']
    for gi, g in enumerate(groups):
        if g['kind'] == 'markov':
            lam = g['lam'] if 'lam' in g else 1.0 - theta / g['zeta']
            g['lam_used'] = lam
            markov += [(g['chi'], lam)] * g['n']
            owner += [gi] * g['n']
    t0 = time.time()
    nb = spec['n_batches']
    bu = max(spec['updates'] // nb, 1)
    out = ts.simulate(norm, k1, k2, alpha, 1.0, n_res, markov=markov, odisc=odisc, mode=mode,
                      theta_ref=spec.get('theta_ref', 1.0), burn_in_updates=spec['burn'],
                      n_batches=nb, batch_updates=bu, seed=spec['seed'],
                      init_states=spec.get('init_states'))
    elapsed = time.time() - t0
    res = tcm.Resident(norm, k1, k2, alpha, 1.0, bc=BC)
    r_res = float(out['batch_res'].mean())
    rs = out['res_stats']
    ben_res = rs[1] / rs[0]
    rows = []
    owner = np.array(owner)
    for gi, g in enumerate(groups):
        idx = np.flatnonzero(owner == gi)
        series = out['batch_rep'][idx].mean(axis=0)
        st = out['stats'][idx].sum(axis=0)
        chi_meas = st[1] / st[0]
        phc, phd = st[3] / st[2], st[5] / st[4]
        if g['kind'] == 'markov':
            chi, lam = g['chi'], g['lam_used']
            lam_t = float(tcm.lambda_theta(lam, theta))
            rho_mf = res.rho(chi, lam_t)
            rho_emp = res.rho(chi, lam_t, phi=(phc, phd))
            rho_iid = res.rho_iid(chi)
            rho_iid_emp = res.R(phd + chi * (phc - phd))
        else:
            chi, lam, lam_t = (1 - g['delta']) * res.r_R, 0.0, 0.0
            rho_mf = res.rho_iid(chi)
            rho_emp = res.R(phd + chi_meas * (phc - phd))
            rho_iid, rho_iid_emp = rho_mf, rho_emp
        r_x = float(series.mean())
        ben_x, cost_x = st[8] / st[7], st[6] / st[0]
        e1 = 0.02
        rows.append(dict(set=spec['set'], rep=spec['rep'], norm=norm, k1=k1, k2=k2, alpha=alpha,
                         n_res=n_res, n_keep=n_keep, mode=mode, theta=theta, label=g['label'],
                         kind=g['kind'], n_mutants=len(idx), chi_nominal=chi, lam=lam, lam_t=lam_t,
                         r_X=r_x, r_X_batch_se=ts.batch_se(series), tau_int_batches=ts.integrated_autocorr_time(series),
                         chi_measured=chi_meas, PhiC_emp=phc, PhiD_emp=phd, r_R_sim=r_res,
                         r_R_MF=res.r_R, PhiC_MF=res.Phi_C, PhiD_MF=res.Phi_D,
                         rho_MF=rho_mf, rho_EMP=rho_emp, rho_iid_MF=rho_iid, rho_iid_EMP=rho_iid_emp,
                         Lambda_sim=(r_res - chi_meas) + BC * (r_x - r_res),
                         Lambda_direct=(BC * (ben_x - ben_res) - (cost_x - ben_res)) / (1 - e1),
                         Lambda_MF=res.payoff(chi, rho_mf),
                         Lambda_EMP=(r_res - chi) + BC * (rho_emp - r_res),
                         record_updates=float(st[9] / len(idx) / n_res), batch_updates=bu, n_batches=nb,
                         elapsed_s=elapsed))
    extra = None
    if spec.get('keep_series'):
        extra = dict(key=f"{spec['set']}_{spec['rep']}", series=out['batch_rep'], batch_updates=bu)
    return rows, extra


def specs_V1():
    out = []
    for alpha in (1.0, 0.8):
        for n_res in (25, 50, 100, 200):
            groups = [dict(label='alternator', kind='markov', chi=0.5, lam=-1.0, n=2),
                      dict(label='iid_chi0.5', kind='markov', chi=0.5, lam=0.0, n=2),
                      dict(label='odisc_0.5', kind='odisc', delta=0.5, n=2)]
            for rep in range(4):
                out.append(dict(set='V1', rep=rep, norm='SJ', k1=4, k2=3, alpha=alpha, n_res=n_res, mode=0,
                                groups=groups, updates=updates_for(4e8, n_res, 2, 4), n_batches=200,
                                burn=300, seed=1000 + 97 * rep + n_res + int(10 * alpha)))
    return out


def specs_V2():
    out = []
    for alpha in (1.0, 0.8):
        for chi in (0.5, 0.9):
            groups = [dict(label=f'zeta{z}_chi{chi}', kind='markov', chi=chi, zeta=z, n=2) for z in (0.25, 1.0, 4.0)]
            for rep in range(4):
                out.append(dict(set='V2', rep=rep, norm='SJ', k1=4, k2=3, alpha=alpha, n_res=100, mode=0,
                                groups=groups, updates=updates_for(1e9, 100, 0, 6), n_batches=400,
                                burn=500, seed=2000 + 31 * rep + int(100 * chi) + int(10 * alpha)))
    return out


def specs_V3():
    out = []
    g = [dict(label='zeta20_chi0.5', kind='markov', chi=0.5, zeta=20.0, n=2)]
    for rep in range(2):
        out.append(dict(set='V3long', rep=rep, norm='SJ', k1=4, k2=3, alpha=0.8, n_res=50, mode=0,
                        groups=g, updates=100000, n_batches=20000, burn=200, seed=3000 + rep, keep_series=True))
    for rep in range(64):
        init = [rep % 2] * 2
        out.append(dict(set='V3short', rep=rep, norm='SJ', k1=4, k2=3, alpha=0.8, n_res=50, mode=0,
                        groups=g, updates=40, n_batches=4, burn=20, seed=3100 + rep, init_states=init))
    return out


def specs_V4():
    out = []
    for alpha in (1.0, 0.8):
        for th in (1.0, 0.5, 0.2, 0.1, 0.05, 0.02):
            groups = [dict(label='alternator', kind='markov', chi=0.5, lam=-1.0, n=2),
                      dict(label='iid_chi0.5', kind='markov', chi=0.5, lam=0.0, n=2),
                      dict(label='persistent_lam0.9', kind='markov', chi=0.5, lam=0.9, n=2)]
            for rep in range(2):
                out.append(dict(set='V4', rep=rep, norm='SJ', k1=4, k2=3, alpha=alpha, n_res=100, mode=1,
                                theta_ref=th, groups=groups, updates=3000, n_batches=100, burn=400,
                                seed=4000 + rep + int(1000 * th) + int(10 * alpha)))
    return out


def specs_V5():
    out = []
    groups = [dict(label='alternator', kind='markov', chi=0.5, lam=-1.0, n=2),
              dict(label='iid_chi0.5', kind='markov', chi=0.5, lam=0.0, n=2),
              dict(label='odisc_0.5', kind='odisc', delta=0.5, n=2)]
    for rep in range(2):
        out.append(dict(set='V5', rep=rep, norm='SC', k1=2, k2=0, alpha=1.0, n_res=100, mode=0,
                        groups=groups, updates=updates_for(4e8, 100, 2, 4), n_batches=200, burn=300,
                        seed=5000 + rep))
    groups = groups[:2]
    for th in (1.0, 0.3, 0.1):
        for rep in range(2):
            out.append(dict(set='V5', rep=rep, norm='SC', k1=2, k2=0, alpha=1.0, n_res=100, mode=1,
                            theta_ref=th, groups=groups, updates=3000, n_batches=100, burn=400,
                            seed=5100 + rep + int(100 * th)))
    return out


def specs_V6():
    out = []
    groups = [dict(label=f'iid_chi{c}', kind='markov', chi=c, lam=0.0, n=2) for c in (0.2, 0.8, 0.95)]
    groups += [dict(label='odisc_0.1', kind='odisc', delta=0.1, n=2)]
    for alpha in (1.0, 0.8):
        for rep in range(2):
            out.append(dict(set='V6', rep=rep, norm='SJ', k1=4, k2=3, alpha=alpha, n_res=100, mode=0,
                            groups=groups, updates=updates_for(4e8, 100, 2, 6), n_batches=200, burn=300,
                            seed=6000 + rep + int(10 * alpha)))
    return out


def specs_V7():
    # chi chosen 0.01 below the finite-population resident reputation measured in a pilot
    pilot = ts.simulate('SS', 1, 2, 0.0, 1.0, 50, markov=[(0.6, 0.0)], burn_in_updates=500,
                        n_batches=50, batch_updates=100, seed=77)
    r_sim = float(pilot['batch_res'].mean())
    chi = round(r_sim - 0.01, 4)
    groups = [dict(label=f'iid_chi{chi}', kind='markov', chi=chi, lam=0.0, n=2),
              dict(label=f'zeta20_chi{chi}', kind='markov', chi=chi, zeta=20.0, n=2)]
    return [dict(set='V7', rep=rep, norm='SS', k1=1, k2=2, alpha=0.0, n_res=50, mode=0, groups=groups,
                 updates=updates_for(2e9, 50, 0, 4), n_batches=400, burn=500, seed=7000 + rep,
                 pilot_r=r_sim) for rep in range(4)]


SETS = dict(V1=specs_V1, V2=specs_V2, V3=specs_V3, V4=specs_V4, V5=specs_V5, V6=specs_V6, V7=specs_V7)


def main(names):
    for name in names:
        specs = SETS[name]()
        t0 = time.time()
        with Pool(4) as pool:
            results = pool.map(job, specs, chunksize=1)
        rows = [r for rs, _ in results for r in rs]
        df = pd.DataFrame(rows)
        tag = name
        df.to_csv(OUT / f'{tag}_runs.csv', index=False)
        series = {e['key']: e['series'] for _, e in results if e is not None}
        if series:
            np.savez_compressed(OUT / f'{tag}_series.npz', **series,
                                batch_updates=np.array([e['batch_updates'] for _, e in results if e is not None]))
        meta = dict(set=name, n_runs=len(specs), wall_s=time.time() - t0,
                    pilot_r=specs[0].get('pilot_r'))
        (OUT / f'{tag}_meta.json').write_text(json.dumps(meta, indent=2))
        print(f'{name}: {len(specs)} runs in {time.time() - t0:.0f} s', flush=True)



def specs_V3b():
    """Finite-population feedback check for the highly persistent mutant of V3:
    vary the number of mutants (1 vs 4) and the population size (50 vs 100 residents)."""
    out = []
    for n_res in (50, 100):
        for n_mut in (1, 4):
            g = [dict(label='zeta20_chi0.5', kind='markov', chi=0.5, zeta=20.0, n=n_mut)]
            for rep in range(2):
                out.append(dict(set='V3b', rep=rep, norm='SJ', k1=4, k2=3, alpha=0.8, n_res=n_res, mode=0,
                                groups=g, updates=updates_for(1.2e9, n_res, 0, n_mut), n_batches=400, burn=300,
                                seed=3500 + 10 * n_res + n_mut + 1000 * rep))
    return out


SETS['V3b'] = specs_V3b


if __name__ == '__main__':
    main(sys.argv[1:] or list(SETS))

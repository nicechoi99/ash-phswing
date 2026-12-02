"""Calibrated-dose campaign pool (963 designs): surrogate cross-validation and learning curve, SHAP and elasticities
(Main Fig. 5b, SI Figs. S15 and S18), plus pool statistics.

    python -X utf8 scripts/run_surrogate_shap.py
"""
import numpy as np
from scipy.stats import spearmanr

import _common as C
from ash_phswing import pool, params


def main():
    d = pool.load()
    ref = C.reference()['pool']
    F = params.lca()
    X = d[pool.FEAT].values
    cv = {}
    for key, y in (('NPV_EU', d.NPV_EU.values), ('GWP_WtE', pool.gwp_at(d, 0.0, F['EF_SOLAR'], F['EF_GRID_NL'])), ('LC', d.LC.values)):
        s = pool.cv_mae_sigma(X, y)[0]
        cv[key] = dict(sigma=s, abs=s * float(y.std()), std=float(y.std()))
    tr = pool.training(d)
    el_lc, el_npv = pool.elasticity(d, 'LC'), pool.elasticity(d, 'NPV_EU')
    sh_npv, sh_lc = pool.shap_importance(d, 'NPV_EU'), pool.shap_importance(d, 'LC')
    stats = dict(n=int(len(d)), n_by_M={int(k): int(v) for k, v in d.groupby('M').size().items()},
                 n_NPV_EU_positive=int((d.NPV_EU > 0).sum()), best_NPV_EU=float(d.NPV_EU.max()),
                 median_NPV_EU_by_M={int(k): float(v) for k, v in d.groupby('M').NPV_EU.median().items()},
                 median_TCI_by_M={int(k): float(v) for k, v in d.groupby('M').TCI.median().items()},
                 rho_naoh_NPV=float(spearmanr(d.naoh2_per_ca, d.NPV_EU)[0]))
    print('pool n = %d (published %d), positive EU NPV %d (published %d)'
          % (stats['n'], ref['n'], stats['n_NPV_EU_positive'], ref['n_NPV_EU_positive']))
    for k, v in cv.items():
        print('five-fold CV MAE %-8s %.4f sigma = %.3f (published %.4f sigma)' % (k, v['sigma'], v['abs'], ref['cv_mae_sigma'][k]))
    print('hold-out MAE of the levelized-cost surrogate: %.3f -> %.3f sigma (published %.3f -> %.3f); mean predictor %.2f sigma'
          % (tr['surrogate_mae_sigma'][0], tr['surrogate_mae_sigma'][1], ref['surrogate_mae_sigma'][0], ref['surrogate_mae_sigma'][1],
             tr['mean_predictor_sigma']))
    print('\nMean |SHAP| on the EU NPV (M$); operating share %.1f %% (published %.1f %%)'
          % (sh_npv['operating_share_pct'], ref['shap_NPV_operating_share']))
    print(C.table([[pool.NICE[k], '%.2f' % v, '%.2f' % ref['shap_NPV_EU'][k]] for k, v in sh_npv['mean_abs_shap'].items()],
                  ['input', 'this code', 'published']))
    print('\nMean |SHAP| on the levelized cost: operating share %.1f %% (published %.1f %%)'
          % (sh_lc['operating_share_pct'], ref['shap_LC_operating_share']))
    print('\nElasticity (% per %)')
    print(C.table([[pool.NICE[k], '%.3f' % v, '%.3f' % el_npv[k]] for k, v in el_lc.items()], ['input', 'levelized cost', 'EU NPV']))
    out = dict(stats=stats, cv=cv, training=tr, elasticity_LC=el_lc, elasticity_NPV_EU=el_npv, shap_NPV_EU=sh_npv, shap_LC=sh_lc)
    print('\nwritten', C.rel(C.write_json('surrogate_shap.json', out)))


if __name__ == '__main__':
    main()

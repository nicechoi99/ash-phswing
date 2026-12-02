"""Analyses of the design campaigns (data/pool/pool_261116cal.csv; 963 retained Aspen solutions at or below the calibrated
Stage I acid dose 0.7396, 1-5 M HCl, priced with ash_phswing.tea on the base-case price set; EU = co-located base,
US = $40/t fee). pool_261026n5.csv keeps the 335 designs of the first campaign, dosed up to 0.85 (load(calibrated=False)).

surrogate      one Gaussian process (Matern 5/2, one length scale per input, white noise) on the 11 inputs FEAT, each stage
               entering as the reagent it receives; quality gate = five-fold CV MAE and a learning curve on a 25 % hold-out
               (mean absolute error in units of the standard deviation of the target)
elasticity     surrogate-based: mean over the pool of [f(x+) - f(x-)] / |f(x)| / ((x+ - x-) / x), with x+ = 1.1 x and
               x- = 0.9 x clipped to the pool box
shap           mean |SHAP| (permutation explainer) of the surrogate on the levelized cost and on the EU NPV
nsga2          max EU NPV against min net GWP per t ash on the surrogate, inside a trust region (see nsga2)
"""
import numpy as np
import pandas as pd

from .paths import POOL_CSV, POOL_CSV_CAL

FEAT = ["HCl_wt_frac", "ASH_CACO3_mult", "ASH_CAOH2_mult", "ASH_SIO2_mult", "ASH_MGO_mult", "dose_rel", "naoh1_per_t",
        "T_B1", "T_B13", "T_B14", "naoh2_per_ca"]
NICE = {"HCl_wt_frac": "HCl concentration", "ASH_CACO3_mult": "Ash CaCO3", "ASH_CAOH2_mult": "Ash Ca(OH)2",
        "ASH_SIO2_mult": "Ash SiO2", "ASH_MGO_mult": "Ash MgO", "dose_rel": "Acid dose, Stage I", "naoh1_per_t": "NaOH dose, Stage II",
        "T_B1": "T, Stage I", "T_B13": "T, Stage II", "T_B14": "T, Stage III",
        "naoh2_per_ca": "NaOH dose, Stage III"}
OPER = {'naoh1_per_t', 'T_B1', 'T_B13', 'T_B14', 'HCl_wt_frac', 'dose_rel', 'naoh2_per_ca'}


DOSE_CAL = 0.7396   # calibrated Stage I acid dose (bench endpoint 7.81 mol/kg); above it the model and the bench leach part


def load(path=None, calibrated=True):
    """Retained campaign designs. Default (2026-11-17): the 963 designs dosed at or below the calibrated Stage I acid dose,
    the range the bench leach supports (data/pool/pool_261116cal.csv); calibrated=False returns the 335 designs of the
    first campaign, dosed up to 0.85 (used only to show where model and bench part)."""
    d = pd.read_csv(path or (POOL_CSV_CAL if calibrated else POOL_CSV))
    return d[d.dose_rel <= DOSE_CAL + 1e-9].reset_index(drop=True) if calibrated else d


class GPSurrogate:
    """Gaussian process on inputs scaled to [0, 1] over the pool box: constant x Matern 5/2 with one length scale per
    input plus white noise, normalized target. The single surrogate of the paper (SHAP, elasticities, learning curve,
    NSGA-II and response maps); five-fold CV MAE on the 963 designs 0.008 sigma (NPV), 0.006 (net GWP), 0.008 (LC)."""

    def __init__(self, lo=None, hi=None):
        self.lo, self.hi = lo, hi

    def fit(self, X, y):
        from sklearn.gaussian_process import GaussianProcessRegressor
        from sklearn.gaussian_process.kernels import Matern, ConstantKernel, WhiteKernel
        X = np.asarray(X, float)
        if self.lo is None:
            self.lo, self.hi = X.min(0), X.max(0)
        self.sc = np.where(self.hi - self.lo == 0, 1.0, self.hi - self.lo)
        k = ConstantKernel(1.0) * Matern(length_scale=np.ones(X.shape[1]), nu=2.5, length_scale_bounds=(0.05, 100)) + WhiteKernel(1e-2)
        self.m = GaussianProcessRegressor(k, normalize_y=True, random_state=0).fit((X - self.lo) / self.sc, y)
        return self

    def predict(self, X):
        return self.m.predict((np.asarray(X, float) - self.lo) / self.sc)


def surrogate(lo=None, hi=None):
    return GPSurrogate(lo, hi)


def shap_values(model, X, n_background=50, seed=0):
    """Permutation SHAP of a fitted surrogate (model-agnostic, so it applies to the Gaussian process)."""
    import shap
    X = np.asarray(X, float)
    bg = X[np.random.RandomState(seed).choice(len(X), min(n_background, len(X)), replace=False)]
    ex = shap.explainers.Permutation(model.predict, shap.maskers.Independent(bg, max_samples=len(bg)), seed=seed)
    return ex(X, max_evals=2 * X.shape[1] + 1).values


def cv_mae_sigma(X, y, seed=0):
    from sklearn.model_selection import KFold
    kf = KFold(5, shuffle=True, random_state=seed); p = np.zeros(len(y))
    for tr, te in kf.split(X):
        p[te] = surrogate(X.min(0), X.max(0)).fit(X[tr], y[tr]).predict(X[te])
    return float(np.mean(np.abs(p - y)) / y.std()), p


def training(d):
    """Learning curve of the surrogate on the levelized cost: hold-out MAE (25 %) against training-set size, in sigma of the
    hold-out, with the MAE of a predictor that returns the training mean."""
    from sklearn.model_selection import train_test_split
    X, y = d[FEAT].values, d['LC'].values
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=0)
    sig = float(np.std(yte))
    sizes = np.linspace(0.15, 1.0, 8)
    tr, te = [], []
    for fr in sizes:
        n = max(20, int(len(Xtr) * fr))
        m = surrogate(X.min(0), X.max(0)).fit(Xtr[:n], ytr[:n])   # inputs scaled over the pool box, as in SI Fig. S18
        tr.append(np.mean(np.abs(m.predict(Xtr[:n]) - ytr[:n])) / sig)
        te.append(np.mean(np.abs(m.predict(Xte) - yte)) / sig)
    return dict(train_sizes=(sizes * len(Xtr)).astype(int).tolist(), mae_train_sigma=[float(v) for v in tr],
                mae_holdout_sigma=[float(v) for v in te], surrogate_mae_sigma=[float(te[0]), float(te[-1])],
                holdout_sigma=sig, mean_predictor_sigma=float(np.mean(np.abs(yte - ytr.mean())) / sig))


def elasticity(d, target):
    X, y = d[FEAT].values, d[target].values
    m = surrogate().fit(X, y)
    y0 = m.predict(X)
    lo, hi = X.min(0), X.max(0)
    e = []
    for j in range(len(FEAT)):
        xp, xm = X.copy(), X.copy()
        xp[:, j] = np.minimum(X[:, j] * 1.10, hi[j])
        xm[:, j] = np.maximum(X[:, j] * 0.90, lo[j])
        dx = (xp[:, j] - xm[:, j]) / X[:, j]
        ok = dx > 1e-6
        e.append(float(np.mean(((m.predict(xp) - m.predict(xm)) / np.abs(y0))[ok] / dx[ok])))
    return {FEAT[i]: e[i] for i in np.argsort(-np.abs(e))}


def shap_importance(d, target):
    X, y = d[FEAT].values, d[target].values
    m = surrogate().fit(X, y)
    imp = np.abs(shap_values(m, X)).mean(0)
    share = 100 * sum(imp[i] for i, f in enumerate(FEAT) if f in OPER) / imp.sum()
    order = np.argsort(-imp)
    return dict(mean_abs_shap={FEAT[i]: float(imp[i]) for i in order}, operating_share_pct=float(share),
                cv_mae_sigma=cv_mae_sigma(X, y)[0], target_std=float(y.std()))


def gwp_at(d, ef, ef_ppa, ef_nl):
    """Net GWP per t ash of every run at power factor ef (linear in ef between the pool's PPA and NL columns)."""
    g_s, g_n = d['GWP_solar_t_ash'].values, d['GWP_grid_t_ash'].values
    return g_s + (ef - ef_ppa) * (g_n - g_s) / (ef_nl - ef_ppa)


SAMP = ["HCl_wt_frac", "ASH_CACO3_mult", "ASH_CAOH2_mult", "ASH_SIO2_mult", "ASH_MGO_mult", "dose_rel", "pH_STG2", "pH_STG3",
        "T_B1", "T_B13", "T_B14"]
DV = ["HCl_wt_frac", "dose_rel", "pH_STG2", "pH_STG3", "T_B1", "T_B13", "T_B14"]
DV_LO = [0.1683 * 0.95, 0.65, 10.5, 12.5, 10.09, 10.09, 10.09]
DV_HI = [0.1683 * 1.05, DOSE_CAL, 11.5, 13.0, 39.91, 39.91, 39.91]


def nsga2(d, ef_ppa, ef_nl, cap=2.5, pop=100, n_gen=200, seed=1):
    """NSGA-II, max EU NPV against min net GWP per t ash, on incinerator power (EF 0, 'WtE') and on the Netherlands grid ('NL').

    The decision variables are those the campaign sampled independently (DV, 5 M HCl +-5 %, Stage I dose up to the calibrated
    0.7396, Stage II and III pH, three temperatures, ash multipliers at 1). Two Gaussian processes map them to the Stage II and
    Stage III NaOH doses, as the Aspen design specifications do; the surrogate on FEAT then predicts NPV and net GWP. Trust
    region: the predictive sd of each objective <= cap x its five-fold CV MAE. The front designs re-solved in Aspen Plus are in
    data/pool/nsga2_aspen_check_261117.csv."""
    from pymoo.core.problem import Problem
    from pymoo.algorithms.moo.nsga2 import NSGA2
    from pymoo.optimize import minimize
    XS = d[SAMP].values.astype(float)
    los, his = XS.min(0), XS.max(0)
    dose = {c: surrogate(los, his).fit(XS, d[c].values) for c in ('naoh1_per_t', 'naoh2_per_ca')}
    X = d[FEAT].values.astype(float)
    lo, hi = X.min(0), X.max(0)
    Y = {'NPV': d['NPV_EU'].values, 'WtE': gwp_at(d, 0.0, ef_ppa, ef_nl), 'NL': gwp_at(d, ef_nl, ef_ppa, ef_nl)}
    gp = {k: surrogate(lo, hi).fit(X, y) for k, y in Y.items()}
    cv = {k: cv_mae_sigma(X, y)[0] * float(y.std()) for k, y in Y.items()}
    XL, XU = np.array(DV_LO), np.array(DV_HI)

    def to_feat(xx):
        S = np.ones((len(xx), len(SAMP)))
        for j, v in enumerate(DV):
            S[:, SAMP.index(v)] = xx[:, j]
        Z = np.ones((len(xx), len(FEAT)))
        for f in FEAT:
            if f in SAMP:
                Z[:, FEAT.index(f)] = S[:, SAMP.index(f)]
        for c, m in dose.items():
            Z[:, FEAT.index(c)] = m.predict(S)
        return Z

    def pred(k, Z):
        m = gp[k]
        return m.m.predict((Z - m.lo) / m.sc, return_std=True)

    class Prob(Problem):
        def __init__(self, key):
            super().__init__(n_var=len(DV), n_obj=2, n_ieq_constr=2, xl=XL, xu=XU)
            self.key = key

        def _evaluate(self, xx, out, *a, **k):
            Z = to_feat(xx)
            n, sn = pred('NPV', Z)
            g, sg = pred(self.key, Z)
            out['F'] = np.c_[-n, g]
            out['G'] = np.c_[sn - cap * cv['NPV'], sg - cap * cv[self.key]]

    fronts = {}
    for key in ('WtE', 'NL'):
        r = minimize(Prob(key), NSGA2(pop_size=pop), ('n_gen', n_gen), seed=seed, verbose=False)
        Xf = np.atleast_2d(r.X)
        Z = to_feat(Xf)
        n, sn = pred('NPV', Z)
        g, sg = pred(key, Z)
        o = np.argsort(g)
        fronts[key] = [dict(x=dict(zip(DV, map(float, Xf[i]))), naoh1_per_t=float(Z[i, FEAT.index('naoh1_per_t')]),
                            naoh2_per_ca=float(Z[i, FEAT.index('naoh2_per_ca')]), NPV=float(n[i]), sd_NPV=float(sn[i]),
                            GWP=float(g[i]), sd_GWP=float(sg[i])) for i in o]
    return dict(cv_mae=cv, cap=cap, bounds=dict(zip(DV, zip(DV_LO, DV_HI))), fronts=fronts,
                summary={k: dict(n=len(v), NPV=[min(p['NPV'] for p in v), max(p['NPV'] for p in v)],
                                 GWP=[min(p['GWP'] for p in v), max(p['GWP'] for p in v)]) for k, v in fronts.items()})

# ash-phswing: pH-swing calcium recovery from incineration fly ash with chlor-alkali reagent regeneration

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24123111.svg)](https://doi.org/10.5281/zenodo.24123111)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)

Code and data behind the techno-economic, life cycle and optimization results of the article *Circular pH-swing-based mineral
carbonation process using municipal solid waste incineration fly ash with integrated electrolytic reagent regeneration*.

## Overview

- The plant treats 240 kt/yr of dry fly ash received at the gate of a large host incinerator. Stage I leaches the ash with HCl
  at a dose calibrated to the onset of aluminum dissolution. Stage II precipitates magnesium and heavy metals with NaOH
  at pH 11.0. Stage III precipitates Ca(OH)2 at pH 13.0.
- Stage IV concentrates the NaCl brine by mechanical vapor recompression (MVR), electrolyzes it in membrane chlor-alkali
  cells and burns the chlorine with the hydrogen to HCl, so the plant buys no HCl or NaOH. Stage V carbonates part of the
  Ca(OH)2 to CaCO3 with the CO2 released in Stage I.
- Aspen Plus V14 (ELECNRTL, RGibbs stages) solves the flowsheet. This package prices the saved solutions (equipment sizing,
  bare-module capital, operating cost, discounted cash flow), computes the annual material and energy inventory, and
  repeats the regional cases, the sensitivity analyses, the Monte Carlo and the surrogate, SHAP and NSGA-II analyses of the
  design campaign.
- The global warming potential (IPCC 2021 GWP100) is given as results, in one table per power case and as recorded columns
  of the design pool. It is not recomputed here.
- Everything else except the flowsheet solves runs from saved data, without Aspen Plus.

## Installation

```bash
git clone https://github.com/nicechoi99/ash-phswing.git
cd ash-phswing
python -m pip install -r requirements.txt
```

Python 3.10 or newer (tested with Python 3.14.4 on Windows 11). `requirements.txt` pins the versions used for the recorded
outputs (numpy, pandas, scipy, scikit-learn, shap, pymoo, pytest). The scripts and tests put `src/` on the path
themselves; `pip install -e .` is optional. The Aspen Plus drivers in `scripts/aspen/` also need pywin32.

## Reproducing the article

| command | reproduces | article item |
|---|---|---|
| `python -m pytest tests` | 21 checks against the published values (about 5 min) | all items below |
| `python scripts/run_base_case.py` | EU base case: capital, operating cost, revenue, NPV, levelized cost, break-even fee, annual inventory; prints the published GWP table | Section 2.3, Fig. 4b-f, SI Tables S17, S19 and S20 |
| `python scripts/run_regions.py` | Europe, United States, Korea and Japan (50,000 and 65,000 JPY/t) | SI Table S27, SI Fig. S14 |
| `python scripts/run_ph3_ladder.py` | Stage III pH 12.2-14.0 and the choice of the design pH | Fig. 3b, SI Fig. S11 |
| `python scripts/run_sensitivity.py` | one-at-a-time ±20% and sourced-range sensitivities, with the chlor-alkali allowance fixed | Fig. 6a, SI Table S29 |
| `python scripts/run_montecarlo.py` | 3,000 triangular draws per region on the sourced ranges | code availability only (ranges of SI Table S29) |
| `python scripts/run_surrogate_shap.py` | Gaussian-process surrogate of the 955 calibrated-dose designs: five-fold CV, learning curve, SHAP, elasticities | Fig. 6b, SI Section S14, SI Fig. S18 |
| `python scripts/run_nsga2.py` | NSGA-II fronts of EU NPV against net GWP on the surrogate, inside its trust region; Aspen re-solve of the 13 front designs | Fig. 5d, SI Section S14 |
| `python scripts/price_pool.py` | re-prices the 347 converged runs among the 348 saved solutions of the first campaign into its 332-run pool | SI Section S14 |

Run the commands from the repository root (`python -X utf8 ...` on Windows consoles). Each script prints its results next to
the published values and writes JSON and CSV files to `results/`.

## Recorded outputs

The [chlor-alkali cost calculation](docs/TEA_basis.md#33-chlor-alkali-plant) explains the
$1,405 gross investment, the $181 allowance for omitted equipment and the $1,224 applied cost
per tonne of annual chlorine capacity. It includes a runnable comparison of four cost assumptions.

Produced by the commands above with the pinned versions; every value agrees with the article to the printed precision.

| quantity | value |
|---|---|
| EU NPV over 20 years, credited tax / without the tax credit (M$) | +7.7 / +6.9 |
| TCI / TDC (M$) | 271.0 / 227.6 |
| cash OPEX / annualized CAPEX / annual cost (M$/yr) | 85.4 / 29.9 / 115.3 |
| revenue (M$/yr): total / treatment fee / surplus HCl / Ca(OH)2 / CaCO3 | 120.1 / 86.0 / 11.3 / 12.6 / 10.2 |
| calcium products Ca(OH)2 + CaCO3 (kt/yr) | 57.7 + 45.4 = 103.1 |
| levelized cost / net levelized cost ($/t) | 1,118 / 175 |
| common price of both products at NPV = 0 / break-even treatment fee, Europe ($/t) | 208 / 349 |
| electricity (GWh/yr) / chlorine capacity (kt/yr) | 328 / 114.8 |
| NPV United States / Korea / Japan 50,000 JPY/t / Japan 65,000 JPY/t (M$) | -254.3 / -151.3 / -22.5 / +60.0 |
| net GWP, incinerator power / EU renewable PPA (kg CO2-eq/t ash) | -445 / -389 |
| product footprint, incinerator power / EU renewable PPA (kg CO2-eq/kg) | 0.029 / 0.160 |
| EU NPV at Stage III pH 12.5 / 13.0 / 13.2 / 13.4 / 14.0 (M$) | -45.3 / +7.7 / +8.3 / +4.4 / -55.1 |
| Monte Carlo, 3,000 draws: EU median (5-95 %) / P(NPV > 0) | -62.5 M$ (-170.4 to +27.0) / 14.3 % |
| Monte Carlo median and P(NPV > 0): Japan 50,000 JPY/t / Korea / United States | -87.9 (6.2 %) / -238.2 (0 %) / -292.7 (0 %) |
| calibrated-dose pool: designs / designs with positive EU NPV / best EU NPV (M$) | 955 / 16 / +11.0 |
| Gaussian-process surrogate, five-fold CV MAE: EU NPV / net GWP / levelized cost (sigma) | 0.009 ($0.7 M) / 0.008 / 0.007 |
| learning curve, levelized cost, hold-out MAE (sigma) | 0.056 -> 0.016 ($5 per t) |
| mean abs. SHAP on EU NPV: Stage III NaOH ratio / HCl concentration (M$); operating share | 42.6 / 37.4; 96 % |
| NSGA-II front, incinerator power: NPV (M$) / net GWP (kg CO2-eq/t ash) | -1.2 to +12.1 / -451.8 to -448.4 |
| Aspen re-solve of the 13 NSGA-II front designs: converged / best EU NPV, incinerator power (M$) | 13 of 13 / +12.1 |
| re-pricing the 347 converged solutions: largest relative difference from the pool table | 1.8e-13 |

## Data

- `data/aspen/design_COMP_p130.json`: saved Aspen Plus solution of the design point (streams and blocks of Stages I-III,
  exported with `ash_phswing.flowsheet.export_pickle`); `data/aspen/ladder/`: the Stage III pH ladder;
  `data/aspen/feeds.json`: feed compositions and acid doses.
- `data/aspen/model/261209_AshpHSwing5M_CaOHion_Full.bkp`: the full design-point flowsheet with the block and stream
  names of the article (SI Fig. S5, SI Table S15), CaOH+ ion pair in the electrolyte chemistry.
  `data/aspen/model/261209_AshpHSwing5M_CaOHion.bkp`: the template that the drivers in `scripts/aspen/` open.
- `data/pool/aspen_pool_261026n5.zip`: the 348 saved campaign solutions (347 meet the convergence gate) and the 350-run log;
  `data/pool/pool_261026n5.csv`: the 332 retained designs priced on the European and US cases.
- `data/pool/pool_261116cal.csv`: the 955 calibrated-dose designs (Stage I dose at or below 0.7396) behind the surrogate,
  SHAP and NSGA-II results, with `pool_261116cal_summary.json`; `data/pool/nsga2_aspen_check_261117.csv`: the Aspen re-solve
  of the 13 NSGA-II front designs. The saved Aspen solutions of the second campaign are not included (about 1 GB); the
  priced table is.
- `data/parameters/`: every cost, region, sensitivity and Monte Carlo input with its source key;
  sources are resolved in `data/parameters/sources.csv`.
- `data/reference/lca_results.csv`: net GWP per t of ash and product footprint for six power cases, at published precision.
- `data/reference/canon_261026n5_reference.json`: the published values that the tests and scripts compare against.
- The tag `261026n5` in file names is the internal build label of this basis.

Method notes: `docs/TEA_basis.md`, `docs/LCA_basis.md`, `docs/optimization_sensitivity.md`.

## What needs Aspen Plus

Only `scripts/aspen/` (Aspen Plus V14 through COM, Windows, pywin32): `run_design_point.py` (design point and Stage III pH
ladder), `run_campaign.py` (350-run Latin-hypercube campaign) and `run_feed_grid.py` (HCl x NaOH feed-concentration grid).
They write the same solution pickles and JSON files that the cost model reads. Stage II and Stage III set-points are met by
bisection on the NaOH feed outside the flowsheet; Stage I is pinned at the calibrated acid dose.

## Not included

- The background emission factors of the life cycle assessment. They come from a licensed database that the article names.
- The scenario and siting tables of the Supporting Information (purchased reagents, BMED, hub with trucked ash, grant,
  non-hazardous residue route, peer cost conventions, carbon credit), which ran on separate scripts.
- Figure scripts and the experimental data (ICP-OES, XRD, TGA); the experimental results are reported in the Supporting
  Information.

## Changes

- Unreleased. The life cycle assessment is given as fixed results; the emission factors and the code that needs them were
  removed. The cost, surrogate and NSGA-II results are unchanged.
- Unreleased. The chlor-alkali estimate now retains the rectifier and explicitly allows
  for the omission of caustic concentration and chlorine liquefaction. The numerical results match
  v1.0.3. The archived version uses the earlier rectifier calculation. For custom parameter files,
  replace the two rectifier cost keys and the reference DC power intensity with
  `chloralkali.excluded_scope_usd_per_t_cl2` (see the parameter table in docs/TEA_basis.md).
- 1.0.3 (2026-12-15): every result follows the article on its final basis. The electrolyte chemistry of the Aspen Plus
  model carries the CaOH+ ion pair; the design point, the Stage III pH ladder, both campaigns and the calibrated-dose pool
  (955 designs) were re-solved on it, and the reference values, tests and documentation were updated (EU NPV +7.7 M$).
  `pool_pricing.price` counts the CaOH+ calcium entering Stage III when it re-prices a saved solution.
  The Aspen Plus files are the 2026-12-09 flowsheets. Supplementary cross-references renumbered to the published
  Supporting Information.
- 1.0.2 (2026-12-02): the surrogate analyses follow the article. One Gaussian process replaces the XGBoost and random-forest
  surrogates; the analyses use the 963 calibrated-dose designs (`data/pool/pool_261116cal.csv`); SHAP is permutation SHAP;
  NSGA-II runs on the sampled campaign variables inside a trust region of the Gaussian process, with the Aspen re-solve of
  its 13 front designs; Bayesian optimization removed; Supplementary cross-references renumbered to the published
  Supporting Information. The cost and LCA results are unchanged.
- 1.0.1 (2026-11-12): documentation brought in line with the article (Stage I dose 10.42 mol HCl per kg in
  `docs/optimization_sensitivity.md`, Stage III NaOH 75.0 t/h in `docs/TEA_basis.md`, 347 of the 350 campaign runs meet the
  convergence gate); the Stage III pH ladder extended to pH 14.0 with three saved solutions (SI Fig. S25a). Every
  published value is unchanged.
- 1.0.0 (2026-11-11): first release.

## License

MIT (see `LICENSE` and `NOTICE`).

## How to cite

Please cite this archive: https://doi.org/10.5281/zenodo.24123111. The DOI resolves to the latest version, and that page lists
the DOI of each version. `CITATION.cff` holds the same record.

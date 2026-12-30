# Life-cycle (GWP100) basis

Method: attributional inventory of the cost model's own flows, cut-off background data, IPCC 2021 GWP100.
`src/ash_phswing/lca.py` computes the inventory (`inventory`) and reads the published results (`results`,
`data/reference/lca_results.csv`). The background emission factors come from a licensed database that the article names. They
are not part of this repository, so the results are a fixed table.

## 1. Two results (ISO 14044:2006/Amd 2:2020)

Substitution is applied only to co-products, never to the functional unit itself, so two quantities are reported:

* **Product footprint** (kg CO2-eq per kg of Ca(OH)2 + PCC, no credit) = burdens / products, where burdens = electricity +
  host heat + purchased HCl and NaOH + deionized water + soda ash + softening sludge + purge make-up water.
* **Net balance per t of dry ash received** (system expansion) = (burdens + landfill of the plant's residue and cake
  - avoided hazardous landfill of the ash received - displaced hydrated lime - displaced conventional PCC) / t ash.

Not counted: the surplus HCl sold (cut-off: no burden, no displacement credit), the CO2 mineralized in Stage V (it is released
from the ash carbonate in Stage I, 21.6 kt/yr; the 1.6 kt/yr that the carbonators vent is counted), the brine purge to deep-well injection (no factor), capital goods and the
ash haul (co-located plant).

## 2. Inventory (`lca.inventory`, EU base case, per year)

| flow | amount | from |
|---|---|---|
| Ca(OH)2 / PCC | 57.8 / 45.4 kt | ProductRevenue |
| ash received / residue + cake landfilled | 240.0 / 88.1 kt | ASH_gate_fee |
| electricity, cells / process | 279.8 / 48.0 GWh | Electrolysis, C_utilities (process power / price) |
| cooling-water service | 57.0 GWh_th x 0.021 kWh_e/kWh_th | C_utilities cooling / cooling-water price |
| host heat, dryers (LP) / low temperature | 154.8 / 47.0 TJ | HostHeat |
| deionized water (carbonator) | 651.3 kt | CarbonatorDesign |
| soda ash / softening sludge | 1.59 / 1.37 kt | BrineSoftening |
| purge make-up water | 132.7 kt | purge make-up cost / $0.35 per m3 |
| HCl and NaOH purchased | 0 | Electrolysis make-up |

## 3. Power and heat cases

* Base: incinerator power, attributional cut-off, power factor 0; the host heat then carries no burden either.
* EU renewable PPA (0.040 kg CO2-eq/kWh), and the average grids of France, the Netherlands, Germany and Korea.
* Host heat is burdened with the electricity the host does not export: (dryer MJ x Cv_LP + low-temperature MJ x Cv_LT) / 3.6
  x the factor of the power case, with Cv_LP = 0.202 and Cv_LT = 0.15. Sensitivities: burden-free heat, and natural-gas steam
  in place of host heat.

## 4. Results (`data/reference/lca_results.csv`)

| case | net (kg CO2-eq/t ash) | footprint (kg CO2-eq/kg) | net, natural-gas steam | net, burden-free heat |
|---|---|---|---|---|
| incinerator power (base) | -445.4 | 0.029 | -338.9 | -445.4 |
| EU renewable PPA | -388.7 | 0.160 | -284.0 | -390.5 |
| France grid | -335.6 | 0.284 | -232.5 | -339.0 |
| Netherlands grid | +183.8 | 1.493 | +270.6 | +164.1 |
| Germany grid | +224.5 | 1.588 | +310.1 | +203.6 |
| Korean grid | +536.0 | 2.313 | +611.8 | +505.3 |

The net balance is zero at a power factor of 0.310 kg CO2-eq/kWh. The product footprint equals that of the conventional
products at 0.195 kg CO2-eq/kWh (SI Section S12).

## 5. Design pool

`data/pool/pool_261116cal.csv` records the net GWP of every design as results: `GWP_host_t_ash` (incinerator power),
`GWP_solar_t_ash` (EU PPA) and `GWP_grid_t_ash` (Netherlands grid). The surrogate and the NSGA-II search read these columns.

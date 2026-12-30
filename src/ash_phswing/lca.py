"""Life cycle results (GWP100) of the co-located plant.

inventory()   annual flows of one evaluated case, computed by the cost model
results()     published net balance and product footprint per power case, read from data/reference/lca_results.csv

Net balance (system expansion) and footprint are defined in docs/LCA_basis.md. The emission factors behind the results are
not part of this repository, so the results are a fixed table and are not recomputed here.
"""
import csv
import os

from . import params, paths


def inventory(q):
    """Annual inventory of one evaluated case (ash_phswing.tea.evaluate)."""
    C = q['_C']
    T = params.tea()
    HOURS = C['op_hr']
    el, rv, ut = q['Electrolysis'], q['ProductRevenue'], q['C_utilities']
    caoh2 = rv['CAOH2']['flow_kg_hr'] * HOURS
    pcc = rv['CACO3_from_CO2']['flow_kg_hr'] * HOURS
    gf = rv['ASH_gate_fee']
    price = C['electricity']
    cool_J = ut.get('cooling', 0.0) / C['cw']
    bs = q.get('BrineSoftening', {}) or {}
    ao = q.get('_added_opex', {})
    ht = q['HostHeat']
    dryer_MJ, aspen_MJ = ht['dryer'] * 1e6, ht['aspen'] * 1e6
    return dict(caoh2_kg=caoh2, pcc_kg=pcc, AP_kg=caoh2 + pcc, ash_in_kg=gf['ash_in_kg_hr'] * HOURS,
                solids_out_kg=gf['waste_solid_out_kg_hr'] * HOURS, kWh_cell=el.get('electricity_kWh_yr', 0.0),
                kWh_proc=(ut.get('electricity', 0.0) / price) if price else 0.0, kWh_th_cool=cool_J / 3.6e6,
                steam_MJ=dryer_MJ + aspen_MJ, dryer_MJ=dryer_MJ, aspen_MJ=aspen_MJ,
                di_kg=q['CarbonatorDesign']['di_water_kg_hr'] * HOURS,
                hcl_sol_kg=el.get('HCl_solution_makeup_kg_hr', 0) * HOURS, naoh_sol_kg=el.get('NaOH_solution_makeup_kg_hr', 0) * HOURS,
                soda_kg=bs.get('soda_ash_kg_hr', 0.0) * HOURS, sludge_kg=bs.get('sludge_kg_hr', 0.0) * HOURS,
                purge_water_kg=ao.get('purge_makeup_water', 0.0) / T['regen.water_usd_m3'] * 1000.0,
                CO2_mineralized_kg=rv['CACO3_from_CO2']['co2_reacted_kg_hr'] * HOURS,
                co2_vent_kg=rv['CACO3_from_CO2'].get('co2_vented_kg_hr', 0.0) * HOURS)


def results():
    """{power case: {column: value}} of data/reference/lca_results.csv."""
    with open(os.path.join(paths.DATA, 'reference', 'lca_results.csv'), encoding='utf-8', newline='') as f:
        return {r.pop('power_case'): {k: float(v) for k, v in r.items()} for r in csv.DictReader(f)}

"""NSGA-II on the Gaussian-process surrogate of the calibrated-dose pool: max EU NPV against min net GWP per t ash on
incinerator power (EF 0, the TEA power case) and on the Netherlands grid, inside the trust region of pool.nsga2 (Main Fig. 6d).
The front designs re-solved in Aspen Plus (13 of 13 converged) are in data/pool/nsga2_aspen_check_261117.csv.

    python -X utf8 scripts/run_nsga2.py
"""
import os
import pandas as pd

import _common as C
from ash_phswing import pool, params, paths


def main():
    F = params.lca()
    d = pool.load()
    ref = C.reference()['pool']['nsga2']
    r = pool.nsga2(d, F['EF_SOLAR'], F['EF_GRID_NL'])
    for key, s in r['summary'].items():
        p = ref[key]
        print('%s: front of %d, NPV %.1f..%.1f M$ (published %.1f..%.1f), GWP %.1f..%.1f kg/t ash (published %.1f..%.1f)'
              % (key, s['n'], s['NPV'][0], s['NPV'][1], p['NPV'][0], p['NPV'][1], s['GWP'][0], s['GWP'][1], p['GWP'][0], p['GWP'][1]))
    v = pd.read_csv(os.path.join(paths.POOL, 'nsga2_aspen_check_261117.csv'))
    w = v[v.front == 'WtE']
    print('Aspen re-solve of the front designs: %d of %d converged; incinerator-power front %.1f..%.1f M$ (best id %d)'
          % (int(v.converged.sum()), len(v), w.NPV_EU.min(), w.NPV_EU.max(), int(w.id[w.NPV_EU.idxmax()])))
    print('written', C.rel(C.write_json('nsga2.json', r)))


if __name__ == '__main__':
    main()

"""Index of averages vs average of indices, on the published 0-100 scores.

Read only, on the host: the dashboard's custom-weight recalculation scores an
area's average indicator scores (index of averages); the published score
averages its sample points' indices.  This measures the gap at equal weights.
"""
import os

import geopandas as gpd
import numpy as np
import yaml

ULI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
GPKG = os.path.join(ULI, 'outputs', 'mexicali_uli_ghsci_results.gpkg')
PARAMS = os.path.join(
    ULI, '..', '..', '_study_region_outputs', 'MX_Mexicali_2025_ULI',
    'MX_Mexicali_2025_ULI_composite_uli_parameters.yml',
)
p = yaml.safe_load(open(PARAMS, encoding='utf-8'))
ind = p['indicators']


def mp100(scores, weights):
    w = np.array(weights, dtype=float)
    w = w / w.sum()
    s = np.array(scores, dtype=float)
    m = (w * s).sum()
    var = (w * (s - m) ** 2).sum()
    return m - 0.6 * var / (70 + 0.6 * m)


for layer in ('manzanas', 'condesa_lotes', 'agebs'):
    g = gpd.read_file(GPKG, layer=layer, ignore_geometry=True)
    cols = {i: f'index_uli__{i}' for i in ind}
    g = g.dropna(subset=['index_uli', *cols.values()])
    out = []
    for _, row in g.iterrows():
        domains = []
        for d, dw in p['domains'].items():
            members = [i for i in ind if d in ind[i]['domains']]
            domains.append(mp100(
                [row[cols[i]] for i in members],
                [ind[i]['weight'] * ind[i]['domains'][d] for i in members],
            ))
        out.append(mp100(domains, list(p['domains'].values())))
    gap = np.array(out) - g['index_uli'].to_numpy()
    print(f'{layer:15} n={len(g):6,}  median gap {np.median(gap):+.2f}  '
          f'P5 {np.percentile(gap, 5):+.2f}  P95 {np.percentile(gap, 95):+.2f}')

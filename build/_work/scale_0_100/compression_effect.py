"""What the 2019 ULI outlier compression would change in the Mexicali AMPI.

Read only: loads the sample point indicators and re-resolves the published
index's goalposts with and without ``outliers: compress``, scoring both with
GHSCI's own functions.  Writes nothing to the database.  Run in the container
from process/:

    /env/bin/python "data/MX/Mexicali Liveability/build/_work/scale_0_100/compression_effect.py"
"""
import copy
import sys
import warnings

sys.path.insert(0, 'subprocesses')
import ghsci  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from _composite_index import (  # noqa: E402
    load_indicator_frame,
    normalise,
    normalise_index_spec,
    prepare,
    resolve_parameters,
    score,
)

warnings.simplefilter('ignore')
r = ghsci.Region('data/MX/MX_Mexicali_2025_ULI.yml')
config = r.config['composite_indices']['uli']
# the database predates the rename of this set (see the manual's gap report)
for indicator in config['indicators']:
    if indicator.get('variable') == 'sp_walk_diversity_community_culture_rec_500m':
        indicator['variable'] = 'sp_walk_diversity_community_culture_recreation_500m'
base = normalise_index_spec('uli', copy.deepcopy(config))
frame = load_indicator_frame(r, [base])
prepared = prepare(frame, base)

runs = {}
for outliers in ('none', 'compress'):
    cfg = copy.deepcopy(config)
    cfg['outliers'] = outliers
    spec = normalise_index_spec('uli', cfg)
    params = resolve_parameters(prepared, spec)
    runs[outliers] = (spec, params, normalise(prepared, params))

print(f'{len(prepared):,} sample points\n')
print(
    f'{"indicator":24} {"span now":>14} {"compressed":>14} '
    f'{"% points moved":>15}',
)
for key in runs['none'][1]['indicators']:
    spans = []
    for outliers in ('none', 'compress'):
        r_ = runs[outliers][2][key]
        spans.append(f'{r_.min():6.1f}-{r_.max():6.1f}')
    entry = runs['compress'][1]['indicators'][key]
    moved = np.nan
    if entry.get('compress'):
        c = entry['compress']
        x = prepared[key]
        moved = 100 * (
            (x > c['mean'] + 2 * c['sd']) & (c['maximum'] > c['mean'] + 3 * c['sd'])
            | (x < c['mean'] - 2 * c['sd']) & (c['minimum'] < c['mean'] - 3 * c['sd'])
        ).mean()
    print(f'{key:24} {spans[0]:>14} {spans[1]:>14} {moved:15.1f}')

scores = {
    o: score(prepared, spec, params)['sp_index_uli']
    for o, (spec, params, _) in runs.items()
}
pen = {
    o: score(prepared, spec, params)['sp_index_uli_penalty']
    for o, (spec, params, _) in runs.items()
}
both = pd.DataFrame(scores).dropna()
print(
    f'\nIndex at sample points: rank correlation '
    f'{both["none"].rank().corr(both["compress"].rank()):.3f}; '
    f'mean |difference| {(both["none"] - both["compress"]).abs().mean():.2f}; '
    f'P95 |difference| {(both["none"] - both["compress"]).abs().quantile(.95):.2f}',
)
print(
    f'Mean penalty: none {pen["none"].mean():.2f}, '
    f'compress {pen["compress"].mean():.2f}',
)
grid = frame['grid_id']
for o in scores:
    by_cell = scores[o].groupby(grid).mean()
    print(f'{o}: grid mean {by_cell.mean():+.2f}, SD {by_cell.std():.2f}')

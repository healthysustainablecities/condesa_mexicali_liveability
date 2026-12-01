"""Score the 0-100 test vectors with GHSCI's composite index scale option.

Cross-checks build/manual/scale_0_100.py (and so recipe R15) against
`_composite_index.py` with `scale: '0-100'`.  Run in the container from
process/:

    /env/bin/python "data/MX/Mexicali Liveability/build/_work/scale_0_100/check_ghsci_scale.py"
"""
import os
import sys

sys.path.insert(0, 'subprocesses')
import pandas as pd  # noqa: E402
import yaml  # noqa: E402
from _composite_index import (  # noqa: E402
    normalise_index_spec,
    resolve_parameters,
    score,
)

HERE = os.path.dirname(os.path.abspath(__file__))
ULI = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(ULI, 'docs', 'manual', 'data')

params = yaml.safe_load(
    open(
        os.path.join(DATA, 'MX_Mexicali_2025_ULI_composite_uli_parameters.yml'),
        encoding='utf-8',
    ),
)
goal = pd.read_csv(os.path.join(DATA, 'uli_100_goalposts_proposed.csv'))
goal = goal.set_index('indicator')
vectors = pd.read_csv(
    os.path.join(DATA, 'uli_100_test_vectors.csv'),
    dtype={'area_id': str},
)

spec = {
    'method': 'ampi',
    'scale': '0-100',
    'domains': {d: {'weight': w} for d, w in params['domains'].items()},
    'indicators': [
        {
            'name': i,
            'variable': f'x__{i}',
            'polarity': e['polarity'],
            'domains': e['domains'],
            'goalposts': {
                'min': float(goal.loc[i, 'min']),
                'max': float(goal.loc[i, 'max']),
            },
        }
        for i, e in params['indicators'].items()
    ],
}
spec = normalise_index_spec('uli_100', spec)
ids = [i['id'] for i in spec['indicators']]
prepared = vectors[[f'x__{i}' for i in params['indicators']]].copy()
prepared.columns = ids
# goalposts are fixed, so the frame they are resolved from does not matter
resolved = resolve_parameters(prepared, spec)
scored = score(prepared, spec, resolved, prefix='')
worst = (scored['uli_100'] - vectors['uli_100']).abs().max()
print(scored[['uli_100']].assign(expected=vectors['uli_100']).round(4))
print('max |GHSCI - prototype|:', worst)
for d in params['domains']:
    diff = (scored[f'uli_100__{d}'] - vectors[f'{d}_100']).abs().max()
    print(f'  {d}: {diff:.2e}')

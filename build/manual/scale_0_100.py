"""Prototype the Urban Liveability Index on a 0-100 scale with fixed goalposts.

Host only; no database.  Reads the published results GeoPackage and the
parameters file of the published index, and:

1. recovers each area's average (transformed) indicator value from its
   published indicator score, which is linear in that value;
2. checks the recovery against raw area columns, and quantifies how far the
   index of an area's averages (what the dashboard's custom weights and a
   small-area recalculation compute) lies from the published average of its
   sample points' indices;
3. re-scores every area against fixed, normative goalposts (basic AMPI,
   Mazziotta & Pareto 2016/2018), aggregating on the 70-130 scale and
   reporting on 0-100;
4. tries domain weight scenarios and each judgement-based goalpost; and
5. writes proposed goalposts, results and test vectors.

    python build/manual/scale_0_100.py [--out build/_work/scale_0_100]

Everything here is a proposal for discussion: the goalposts marked
'judgement' await the team's confirmation.
"""

import argparse
import os
import sqlite3

import numpy as np
import pandas as pd
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
GPKG = os.path.join(ROOT, 'outputs', 'mexicali_uli_ghsci_results.gpkg')
PARAMS = os.path.join(
    ROOT,
    'docs',
    'manual',
    'data',
    'MX_Mexicali_2025_ULI_composite_uli_parameters.yml',
)
LAYERS = [
    'region',
    'agebs',
    'manzanas',
    'grid_100m',
    'condesa_fraccionamientos',
    'condesa_lotes',
]
AMPI_RANGE = 60.0
FLOOR = 70.0  # the basic AMPI's score at the worst goalpost

# Lancet Global Health 2022 (Cerin et al.) minimum thresholds for walking
# for transport; to be verified before any use beyond this prototype
DENSITY_TARGET = 5700.0  # persons per km2
INTERSECTION_TARGET = 100.0  # intersections per km2


# ---------------------------------------------------------------------------
# Proposed goalposts: (worst-or-floor, best-or-target) in the indicator's own
# units, as Min and Max of the value; polarity says which end is better.

BOUNDED = 'bounded'
JUDGEMENT = 'judgement'
RELATIVE = 'relative in construction'


def proposed_goalposts():
    """Each indicator's proposed (min, max), basis and rationale."""
    g = {}
    access = (
        'parks public_transport fresh_food convenience primary_school '
        'primary_healthcare care_support ccr_any police_2km fire_3km '
        'cycle_low_stress_food'
    ).split()
    for i in access:
        g[i] = (
            0.0,
            1.0,
            BOUNDED,
            'soft-threshold access score: 0 = none nearby, 1 = at the door',
        )
    for i in (
        'div_fresh_food_500m div_education_500m div_health_500m '
        'div_care_500m div_ccr_500m job_diversity'
    ).split():
        g[i] = (
            0.0,
            1.0,
            BOUNDED,
            'diversity share: 0 = no kinds present, 1 = every kind',
        )
    g['lpugs'] = (0.0, 1.0, BOUNDED, 'access score to large green space')
    g['petrol_250m'] = (
        0.0,
        1.0,
        BOUNDED,
        'share at 250 m or more from a petrol station',
    )
    g['manufacturing_1000m'] = (
        0.0,
        1.0,
        BOUNDED,
        'share with manufacturing employment within 1 km',
    )
    g['blue_space'] = (
        60.0,
        100.0,
        BOUNDED,
        "the project's ladder: 60 beyond 1.5 km to 100 within 200 m",
    )
    for i in ('heat_exposure', 'heat_sensitivity', 'adaptive_capability'):
        g[i] = (
            0.0,
            100.0,
            RELATIVE,
            'GUHVI sub-index, 0-100, but scaled between the city minimum '
            'and maximum (observed 0 and 100)',
        )
    g['vegetation'] = (
        0.0,
        0.3,
        JUDGEMENT,
        'NDVI: 0 = bare or sealed, 0.3 = moderate vegetation, a reachable '
        'target for an arid city',
    )
    g['major_roads'] = (
        0.0,
        4000.0,
        JUDGEMENT,
        'length of major road within 300 m: none is best; 4 km (about the '
        "study region's 95th percentile) is worst",
    )
    g['block_size'] = (
        400.0,
        2000.0,
        JUDGEMENT,
        'block perimeter: 400 m (a 100 m block) or less is best; 2 km or '
        'more is worst',
    )
    g['walkability'] = (
        0.0,
        1.0,
        RELATIVE,
        'percentile rank of walkability within Mexicali, attenuated by '
        'daytime thermal comfort: relative until replaced by an absolute '
        'form',
    )
    return g


SENSITIVITY = {
    'vegetation': [(0.0, 0.2), (0.0, 0.5)],
    'major_roads': [(0.0, 2500.0), (0.0, 6000.0)],
    'block_size': [(400.0, 1500.0), (400.0, 3000.0)],
}


# ---------------------------------------------------------------------------
# The method


def mpi(scores, weights):
    """Weighted Mazziotta-Pareto composite of rows of scores (70-130 scale).

    M - S^2/M, with M and S the weighted mean and standard deviation of the
    scores of each row; rows with any missing score are missing.
    """
    v = scores.to_numpy(dtype='float64')
    w = np.asarray(weights, dtype='float64')
    w = w / w[w > 0].sum()
    keep = w > 0
    v, w = v[:, keep], w[keep]
    mean = (v * w).sum(axis=1)
    sd = np.sqrt(((v - mean[:, None]) ** 2 * w).sum(axis=1))
    out = mean - sd * sd / mean
    out[np.isnan(v).any(axis=1)] = np.nan
    return pd.Series(out, index=scores.index)


def to_100(r):
    """Relabel the basic AMPI scale (70-130) as 0-100."""
    return (r - FLOOR) / (AMPI_RANGE / 100.0)


def closed_form_100(s, weights):
    """The same composite computed directly from 0-100 scores."""
    v = s.to_numpy(dtype='float64')
    w = np.asarray(weights, dtype='float64')
    w = w / w[w > 0].sum()
    m = (v * w).sum(axis=1)
    var = ((v - m[:, None]) ** 2 * w).sum(axis=1)
    return pd.Series(m - 0.6 * var / (70 + 0.6 * m), index=s.index)


def normalise_fixed(x, lo, hi, polarity):
    """Basic AMPI against fixed goalposts, x clipped to them (70-130)."""
    r = FLOOR + AMPI_RANGE * (x.clip(lo, hi) - lo) / (hi - lo)
    return r if polarity == 'positive' else 200 - r


def normalise_published(x, entry):
    sign = 1.0 if entry['polarity'] == 'positive' else -1.0
    return 100 + sign * AMPI_RANGE * (x - entry['reference']) / (
        entry['max'] - entry['min']
    )


def domain_members(params):
    members = {d: {} for d in params['domains']}
    for i, e in params['indicators'].items():
        for d, share in e['domains'].items():
            members[d][i] = e['weight'] * share
    return members


def composite(r, params, domain_weights=None):
    """Domains and index from indicator scores r (70-130 columns by id)."""
    out = {}
    for d, members in domain_members(params).items():
        ids = list(members)
        out[d] = mpi(r[ids], [members[i] for i in ids])
    domains = pd.DataFrame(out)
    weights = [
        (domain_weights or {}).get(d, params['domains'][d])
        for d in domains.columns
    ]
    return domains, mpi(domains, weights)


# ---------------------------------------------------------------------------
# Data


def read_layer(con, layer, ids, domains):
    cols = (
        ['area_id', 'area_name', 'pop_est']
        + ['index_uli', 'index_uli_mean', 'index_uli_penalty']
        + [f'index_uli__{i}' for i in ids]
        + [f'index_uli__{d}' for d in domains]
        + [
            'ext_ndvi',
            'ext_block_perimeter_m',
            'ext_major_road_length_300m',
            'walk_dl_300',
            'local_nh_population_density',
            'local_nh_intersection_density',
            'utci_day_mean',
        ]
    )
    present = [r[1] for r in con.execute(f'pragma table_info("{layer}")')]
    cols = [c for c in cols if c in present]
    df = pd.read_sql(
        f'select {", ".join(chr(34) + c + chr(34) for c in cols)} '
        f'from "{layer}"',
        con,
    )
    if 'area_id' not in df:
        df['area_id'] = df.index.astype(str)
    df.insert(0, 'layer', layer)
    return df


def recover(df, params, centre):
    """Each area's average prepared value, from its published score."""
    x = {}
    for i, e in params['indicators'].items():
        r = df[f'index_uli__{i}'] + (100 - centre)
        sign = 1.0 if e['polarity'] == 'positive' else -1.0
        x[i] = e['reference'] + sign * (r - 100) * (e['max'] - e['min']) / (
            AMPI_RANGE
        )
    return pd.DataFrame(x, index=df.index)


def absolute_walkability(df, lam=0.5, heat=(30.0, 50.0)):
    """An absolute walkability for areas, from their component averages.

    Mean of daily living (of 3), population and intersection density against
    health thresholds, each capped at 1, attenuated by daytime thermal comfort
    as the published walkability is.  Computed from area averages, so only an
    approximation of a sample point calculation.
    """
    need = [
        'walk_dl_300',
        'local_nh_population_density',
        'local_nh_intersection_density',
        'utci_day_mean',
    ]
    if not all(c in df for c in need):
        return pd.Series(np.nan, index=df.index)
    parts = pd.concat(
        [
            (df['walk_dl_300'] / 3).clip(0, 1),
            (df['local_nh_population_density'] / DENSITY_TARGET).clip(0, 1),
            (df['local_nh_intersection_density'] / INTERSECTION_TARGET).clip(
                0,
                1,
            ),
        ],
        axis=1,
    ).mean(axis=1)
    h = ((df['utci_day_mean'] - heat[0]) / (heat[1] - heat[0])).clip(0, 1)
    return parts * (1 - lam * h)


# ---------------------------------------------------------------------------
# Run


def spearman(a, b):
    """Rank correlation without scipy."""
    ok = a.notna() & b.notna()
    return float(a[ok].rank().corr(b[ok].rank()))


def weighted_mean(values, weights):
    ok = values.notna() & weights.notna() & (weights > 0)
    return float((values[ok] * weights[ok]).sum() / weights[ok].sum())


def main(out):
    os.makedirs(out, exist_ok=True)
    with open(PARAMS, encoding='utf-8') as f:
        params = yaml.safe_load(f)
    centre = float(params.get('centre', 100))
    ids = list(params['indicators'])
    domains = list(params['domains'])
    goal = proposed_goalposts()
    missing = set(ids) - set(goal)
    assert not missing, missing

    con = sqlite3.connect(f'file:{GPKG}?mode=ro', uri=True)
    frames = {layer: read_layer(con, layer, ids, domains) for layer in LAYERS}
    report = []

    def say(line=''):
        print(line)
        report.append(line)

    # 1-2. recovery and its checks
    say('# Recovery of area averages')
    checks = {
        'vegetation': 'ext_ndvi',
        'block_size': 'ext_block_perimeter_m',
        'major_roads': 'ext_major_road_length_300m',
    }
    results = {}
    for layer, df in frames.items():
        x = recover(df, params, centre)
        for i, column in checks.items():
            if column in df:
                d = (x[i] - df[column]).abs()
                say(
                    f'- {layer}: {i} vs {column}: max |diff| '
                    f'{d.max():.3g}, median {d.median():.3g}',
                )
        # index of averages at the published goalposts
        r_pub = pd.DataFrame(
            {i: normalise_published(x[i], params['indicators'][i]) for i in ids},
        )
        dom_pub, uli_pub = composite(r_pub, params)
        df['uli_index_of_averages'] = uli_pub - (100 - centre)
        for d in domains:
            df[f'{d}_index_of_averages'] = dom_pub[d] - (100 - centre)
        # 0-100 against fixed goalposts
        r_fix = pd.DataFrame(
            {
                i: normalise_fixed(
                    x[i],
                    goal[i][0],
                    goal[i][1],
                    params['indicators'][i]['polarity'],
                )
                for i in ids
            },
        )
        dom_fix, uli_fix = composite(r_fix, params)
        df['uli_100'] = to_100(uli_fix)
        for d in domains:
            df[f'{d}_100'] = to_100(dom_fix[d])
        for i in ids:
            df[f'x__{i}'] = x[i]
            df[f's100__{i}'] = to_100(r_fix[i])
        # closed form agrees
        s_dom = dom_fix.apply(to_100)
        cf = closed_form_100(s_dom, [params['domains'][d] for d in domains])
        say(
            f'- {layer}: closed form vs relabelled, max |diff| '
            f'{(cf - df["uli_100"]).abs().max():.2e}',
        )
        # absolute walkability alternative
        w_abs = absolute_walkability(df)
        if w_abs.notna().any():
            r_alt = r_fix.copy()
            r_alt['walkability'] = normalise_fixed(w_abs, 0, 1, 'positive')
            _, uli_alt = composite(r_alt, params)
            df['uli_100_walk_absolute'] = to_100(uli_alt)
            df['x__walkability_absolute'] = w_abs
        # domain weight scenarios
        for d in domains:
            for factor, tag in ((2.0, 'x2'), (0.0, 'off')):
                weights = dict(params['domains'])
                weights[d] = factor
                _, u = composite(r_fix, params, weights)
                df[f'uli_100__{d}_{tag}'] = to_100(u)
        # judgement goalposts
        for i, alternatives in SENSITIVITY.items():
            for lo, hi in alternatives:
                r_alt = r_fix.copy()
                r_alt[i] = normalise_fixed(
                    x[i],
                    lo,
                    hi,
                    params['indicators'][i]['polarity'],
                )
                _, u = composite(r_alt, params)
                df[f'uli_100__{i}_{lo:g}_{hi:g}'] = to_100(u)
        results[layer] = df

    # gap between the index of averages and the average of indices
    say('\n# Index of averages vs published average of point indices')
    for layer, df in results.items():
        d = df['uli_index_of_averages'] - df['index_uli']
        say(
            f'- {layer}: n={d.notna().sum()}, median {d.median():+.2f}, '
            f'P5-P95 {d.quantile(.05):+.2f} to {d.quantile(.95):+.2f}, '
            f'Spearman {spearman(df["uli_index_of_averages"], df["index_uli"]):.3f}',
        )

    # region summaries
    say('\n# Region scores')
    grid, lots, reg = (
        results['grid_100m'],
        results['condesa_lotes'],
        results['region'],
    )
    rows = []
    for name, df, weights in (
        ('Study region (grid, population weighted)', grid, grid['pop_est']),
        (
            'Condesa (lots, equal weights)',
            lots,
            pd.Series(1.0, index=lots.index),
        ),
    ):
        row = {'region': name}
        for col in ['index_uli', 'uli_index_of_averages', 'uli_100']:
            row[col] = weighted_mean(df[col], weights)
        for col in ['uli_100_walk_absolute']:
            if col in df:
                row[col] = weighted_mean(df[col], weights)
        for d in domains:
            row[f'{d}_100'] = weighted_mean(df[f'{d}_100'], weights)
        for col in df.columns:
            if col.startswith('uli_100__'):
                row[col] = weighted_mean(df[col], weights)
        rows.append(row)
    for _, r in reg.iterrows():
        row = {
            'region': f'{r["area_name"] or r["area_id"]} (index of region averages)',
            'index_uli': r['index_uli'],
            'uli_index_of_averages': r['uli_index_of_averages'],
            'uli_100': r['uli_100'],
        }
        for d in domains:
            row[f'{d}_100'] = r[f'{d}_100']
        rows.append(row)
    summary = pd.DataFrame(rows)
    summary.to_csv(os.path.join(out, 'region_summary.csv'), index=False)
    for _, r in summary.iterrows():
        say(
            f"- {r['region']}: published {r['index_uli']:+.1f}; index of "
            f"averages {r['uli_index_of_averages']:+.1f}; 0-100 "
            f"{r['uli_100']:.1f}"
            + (
                f"; absolute walkability {r['uli_100_walk_absolute']:.1f}"
                if pd.notna(r.get('uli_100_walk_absolute'))
                else ''
            ),
        )

    say('\n# Domains on 0-100')
    for _, r in summary.iterrows():
        say(
            f"- {r['region']}: "
            + ', '.join(f'{d} {r[f"{d}_100"]:.1f}' for d in domains),
        )

    say('\n# Indicators on 0-100 (population-weighted study region; Condesa)')
    for i in ids:
        a = weighted_mean(grid[f's100__{i}'], grid['pop_est'])
        b = lots[f's100__{i}'].mean()
        say(f'- {i}: {a:.1f}; {b:.1f}')

    say('\n# Distribution of 0-100 scores by area')
    for layer in ('manzanas', 'condesa_lotes', 'grid_100m', 'agebs'):
        s = results[layer]['uli_100']
        say(
            f'- {layer}: P5 {s.quantile(.05):.1f}, P25 {s.quantile(.25):.1f}, '
            f'median {s.median():.1f}, P75 {s.quantile(.75):.1f}, '
            f'P95 {s.quantile(.95):.1f} (min {s.min():.1f}, max {s.max():.1f})',
        )
        rel = results[layer]['index_uli']
        say(
            f'  Spearman with the published relative score: '
            f'{spearman(s, rel):.3f}',
        )

    # goalposts table
    gp = pd.DataFrame(
        [
            {
                'indicator': i,
                'variable': params['indicators'][i]['variable'],
                'polarity': params['indicators'][i]['polarity'],
                'transform': params['indicators'][i]['transform'],
                'min': goal[i][0],
                'max': goal[i][1],
                'basis': goal[i][2],
                'rationale': goal[i][3],
                'domains': params['indicators'][i]['domains'],
                'observed_inf': params['indicators'][i]['inf'],
                'observed_sup': params['indicators'][i]['sup'],
                'study_region_mean': params['indicators'][i]['reference'],
            }
            for i in ids
        ],
    )
    gp.to_csv(os.path.join(out, 'uli_100_goalposts_proposed.csv'), index=False)

    # test vectors: both regions, and manzanas and lots at P10, P50, P90
    picks = []
    for layer in ('region',):
        picks += [results[layer].iloc[[k]] for k in range(len(results[layer]))]
    for layer in ('manzanas', 'condesa_lotes'):
        df = results[layer].dropna(subset=['uli_100']).sort_values('uli_100')
        for q in (0.1, 0.5, 0.9):
            picks.append(df.iloc[[int(q * (len(df) - 1))]])
    tv = pd.concat(picks)
    keep = (
        ['layer', 'area_id', 'area_name']
        + [f'x__{i}' for i in ids]
        + [f's100__{i}' for i in ids]
        + [f'{d}_100' for d in domains]
        + ['uli_100']
        + [f'uli_100__{d}_x2' for d in domains]
        + [f'uli_100__{d}_off' for d in domains]
        + ['index_uli', 'uli_index_of_averages']
    )
    tv[[c for c in keep if c in tv]].to_csv(
        os.path.join(out, 'uli_100_test_vectors.csv'),
        index=False,
        float_format='%.6f',
    )

    # area results
    for layer in ('manzanas', 'condesa_lotes', 'agebs', 'grid_100m'):
        cols = ['layer', 'area_id', 'pop_est', 'index_uli']
        cols += [
            c
            for c in results[layer].columns
            if c.startswith('uli_') or c.endswith('_100')
        ]
        results[layer][cols].to_csv(
            os.path.join(out, f'{layer}_uli_100.csv'),
            index=False,
            float_format='%.4f',
        )

    with open(os.path.join(out, 'report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(report) + '\n')
    return results, summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument(
        '--out',
        default=os.path.join(ROOT, 'build', '_work', 'scale_0_100'),
    )
    main(parser.parse_args().out)

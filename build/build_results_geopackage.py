"""Build the GHSCI results GeoPackage and data dictionary for the ULI.

Writes, following OUTPUT_SPECIFICATION.md:

``outputs/mexicali_uli_ghsci_results.gpkg`` (EPSG:6366)
    One layer per reference scale -- ``region``, ``grid_100m``, ``agebs``,
    ``manzanas``, ``condesa_fraccionamientos`` and ``condesa_lotes`` -- with
    the reference geometry, ``area_id``, ``area_name``, ``area_sqm`` and
    ``pop_2025`` from ``geography/mexicali_reference_areas.gpkg``, then one
    column per indicator.  Every reference area within the analysed study
    region is listed (a point on its surface inside ``urban_study_region``, as
    the dashboard exports them); an area with no value for an indicator has an
    empty cell.

``outputs/mexicali_uli_ghsci_data_dictionary.csv``
    One row per variable: the specification's ``variable``, ``description``,
    ``units``, ``statistic``, ``scale`` and ``source`` (the configured records
    of the datasets its calculation reads; see :func:`variable_datasets`),
    then the Spanish
    description, category, dashboard theme, direction, the layers where the
    value is population weighted, how many areas of each layer hold a value,
    and notes (censored distances).

Values are read at full precision from the MX_Mexicali_2025_ULI analysis
database (``indicators_<scale>`` tables), not from the rounded dashboard
tiles.  The *set* of variables is the indicator dashboard's: its export
(``process/subprocesses/_export_dashboard.py``) supplies the variable list,
descriptions, units and statistics, and ``canonical_columns`` from the same
module maps each variable to the physical column holding it at each scale
(population-weighted aggregates carry a ``pop_`` prefix in the tables).

Run inside the GHSCI container after the analysis and the dashboard export::

    python build/build_results_geopackage.py /export/mexicali
"""

import csv
import json
import os
import re
import sys
from datetime import date

import geopandas as gpd
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(HERE)
DATA = os.path.dirname(os.path.dirname(PROJECT_DIR))
PROCESS = os.path.dirname(DATA)
REFERENCE = os.path.join(
    PROJECT_DIR, 'geography', 'mexicali_reference_areas.gpkg'
)
OUTPUTS = os.path.join(PROJECT_DIR, 'outputs')
TARGET = os.path.join(OUTPUTS, 'mexicali_uli_ghsci_results.gpkg')
DICTIONARY = os.path.join(OUTPUTS, 'mexicali_uli_ghsci_data_dictionary.csv')
CRS = 'EPSG:6366'
CONFIG = 'data/MX/MX_Mexicali_2025_ULI'

# reference layer -> (dashboard scale, indicator table, source id column).
# The id columns are the source identifiers the reference geometries are keyed
# by (build_reference_areas.py), not GHSCI's row identifiers (ogc_fid): the
# lots were imported from a filtered copy, so only 12 of 14,686 row numbers
# coincide with a lot's ID.
LAYERS = {
    'region': [
        ('region_mexicali', 'indicators_region_mexicali', 'area_id'),
        ('region_condesa', 'indicators_region_condesa', 'area_id'),
    ],
    'grid_100m': [('grid', 'indicators_100m_2025', 'grid_id')],
    'agebs': [('agebs', 'indicators_agebs', 'cvegeo')],
    'manzanas': [('manzanas', 'indicators_manzanas', 'cvegeo')],
    'condesa_fraccionamientos': [
        (
            'condesa_fraccionamientos',
            'indicators_condesa_fraccionamientos',
            'fid',
        ),
    ],
    'condesa_lotes': [('condesa_lotes', 'indicators_condesa_lotes', 'id')],
}
REFERENCE_COLUMNS = ['area_id', 'area_name', 'area_sqm', 'pop_2025']

# Dataset record fields, in the order they are reported.  Only what the region
# configuration records for a dataset is reported: nothing is added to it.
RECORD_FIELDS = ('source', 'publication_date', 'licence', 'url', 'citation')
QUOTED = re.compile(r"'([^']+)'")


def _english(value):
    if isinstance(value, dict):
        return value.get('en') or next(iter(value.values()), '')
    return value or ''


def render(label, record):
    """A configured dataset record, as recorded, with the fields it has."""
    fields = [
        str(record.get(field)).strip()
        for field in RECORD_FIELDS
        if record.get(field) not in (None, '')
    ]
    return f'{label}: {", ".join(fields)}' if fields else label


def dataset_records(config, linked_specs):
    """Every dataset the region configuration records, rendered, by key.

    Keys: ``OpenStreetMap``, ``population``, ``poi:<name>`` for each
    ``points_of_interest`` entry, ``euclid:<name>`` for each straight-line
    catchment destination, and ``linked:<name>`` for each linkage source.
    Points of interest are labelled by their recorded source, since several
    entries (the DENUE categories) are filters of one dataset.
    """
    records = {}
    osm = config.get('OpenStreetMap') or {}
    if osm:
        records['OpenStreetMap'] = render('OpenStreetMap', osm)
    population = config.get('population') or {}
    if population:
        records['population'] = render(
            population.get('name') or 'population',
            {
                **population,
                'url': population.get('url') or population.get('source_url'),
            },
        )
    for name, entry in (config.get('points_of_interest') or {}).items():
        entry = entry or {}
        records[f'poi:{name}'] = render(
            entry.get('source') or entry.get('dest_name_full') or name,
            {k: v for k, v in entry.items() if k != 'source'},
        )
    accessibility = config.get('accessibility') or {}
    for entry in (accessibility.get('euclidean') or {}).get(
        'destinations',
    ) or []:
        records[f'euclid:{entry["name"]}'] = render(
            entry.get('dest_name_full') or entry['name'],
            entry,
        )
    for name, spec in (linked_specs or {}).items():
        records[f'linked:{name}'] = render(
            _english(spec.get('label')) or name,
            spec,
        )
    return records


def _destination_names(where):
    return QUOTED.findall(str(where or ''))


def variable_datasets(variable, family, config, linked_specs):
    """The configured datasets a variable's calculation reads, by record key.

    Traced through the configuration: the street network for network
    measures; the points of interest named by the destination filters behind
    a destination, activity centre, combined access set or diversity set;
    population for density and walkability; the straight-line catchment
    destination; and the linked source, including a linked heat measure
    adjusting walkability.  Datasets the configuration does not record (the
    Earth Engine heat indicators) and derived scores (composite indices) have
    none.
    """
    fid, group = family.get('id', ''), family.get('group', '')
    pedestrian = (config.get('accessibility') or {}).get('pedestrian') or {}
    specs = pedestrian.get('destinations') or []
    by_name = {d['name']: d for d in specs}
    by_category = {}
    for d in specs:
        by_category.setdefault(d.get('category'), []).append(d)
    keys, names = [], []
    if fid == 'context':
        # each context variable reads one dataset, or none (area)
        if variable.startswith('intersection'):
            return ['OpenStreetMap']
        if variable.startswith('pop_'):
            return ['population']
        return []
    network = group in (
        'destination',
        'activity_centre',
        'combined',
        'diversity',
    ) or fid in ('core_access', 'walkability', 'walkability_variants')
    if network:
        keys.append('OpenStreetMap')
    if fid in ('walkability', 'walkability_variants'):
        keys.append('population')
    if fid in by_name:
        names += _destination_names(by_name[fid].get('where'))
    elif group == 'activity_centre':
        rest = fid[len('activity_centre_') :]
        for centre, spec in (pedestrian.get('activity_centres') or {}).items():
            if isinstance(spec, dict) and rest.startswith(f'{centre}_'):
                for category in spec.get('categories') or []:
                    for d in by_category.get(category, []):
                        names += _destination_names(d.get('where'))
    elif group == 'combined':
        combined = pedestrian.get('combined_access') or {}
        for key, spec in combined.items():
            prefix = 'all' if key == 'standard' else f'all_{key}'
            if isinstance(spec, dict) and fid in (
                f'{prefix}_strict',
                f'{prefix}_lenient',
            ):
                for category in spec.get('categories') or []:
                    for d in by_category.get(category, []):
                        names += _destination_names(d.get('where'))
    elif group == 'diversity':
        spec = (pedestrian.get('diversity') or {}).get(
            fid[len('diversity_') :],
        ) or {}
        for where in (spec.get('groups') or {}).values():
            names += _destination_names(where)
    elif fid == 'walkability_variants':
        block = config.get('walkability_variants') or {}
        names += list(block.get('daily_living') or [])
        for measure in (block.get('heat') or {}).values():
            column = str((measure or {}).get('variable') or '')
            column = column[len('sp_') :] if column.startswith('sp_') else column
            for name, spec in (linked_specs or {}).items():
                if column in spec['outputs'].values():
                    keys.append(f'linked:{name}')
    elif fid.startswith('linked_'):
        keys.append(f'linked:{fid[len("linked_") :]}')
    elif fid == 'catchments':
        for entry in (
            (config.get('accessibility') or {}).get('euclidean') or {}
        ).get('destinations') or []:
            if entry['name'] in variable:
                keys.append(f'euclid:{entry["name"]}')
    # points of interest named in the variable itself (core access measures)
    poi = config.get('points_of_interest') or {}
    names += [n for n in poi if n in variable]
    keys += [f'poi:{n}' for n in dict.fromkeys(names) if n in poi]
    return list(dict.fromkeys(keys))


def region():
    """The analysed region, with the exporter's column resolution."""
    for path in (PROCESS, os.path.join(PROCESS, 'subprocesses')):
        if path not in sys.path:
            sys.path.insert(0, path)
    os.chdir(PROCESS)
    import ghsci
    from _export_dashboard import canonical_columns
    from _linkage_indicators import linkage_config

    r = ghsci.Region(CONFIG)
    return r, canonical_columns, linkage_config(r) or {}


def read_table(r, canonical_columns, table, id_column, wanted):
    """Full-precision values of the wanted variables, keyed by source id.

    Returns the values, the variables whose physical column was a
    population-weighted aggregate, and any variables not found.
    """
    resolved = canonical_columns(r, table)
    present = [c for c in wanted if c in resolved]
    select = [f'"{id_column}"::text AS area_id'] + [
        f'"{resolved[c][0]}" AS "{c}"' for c in present
    ]
    frame = r.get_df(f'SELECT {", ".join(select)} FROM {table}')
    frame = frame.set_index('area_id')
    # get_df returns pyarrow-backed columns; plain floats write to the
    # GeoPackage as REAL, with nulls left empty
    frame = frame.apply(pd.to_numeric, errors='coerce').astype('float64')
    weighted = {c for c in present if resolved[c][1] == 'weighted'}
    return frame, weighted, [c for c in wanted if c not in resolved]


def check_geometry(r, table, id_column, reference):
    """Share of the table's areas lying within the reference area of that id.

    Guards the join on identifiers: an id that meant something else in the
    table would pass an id match and put values on the wrong area.
    """
    areas = r.get_gdf(
        f'SELECT "{id_column}"::text AS area_id, '
        f'ST_PointOnSurface(geom) AS geom FROM {table}',
        geom_col='geom',
    ).to_crs(CRS)
    points = areas.set_index('area_id').geometry
    shapes = reference.set_index('area_id').geometry
    common = points.index.intersection(shapes.index)
    inside = points[common].within(shapes[common].buffer(1))
    return len(common), float(inside.mean()) if len(common) else 0.0


def study_region(r):
    """The analysed urban study region, as one geometry in EPSG:6366."""
    return (
        r.get_gdf(
            'SELECT ST_Union(geom) AS geom FROM urban_study_region',
            geom_col='geom',
        )
        .to_crs(CRS)
        .geometry.iloc[0]
    )


def within_region(frame, region):
    """Whether each area belongs to the analysed study region.

    The dashboard exporter's rule (``_export_dashboard.WITHIN_REGION``): an
    area belongs where a point on its surface lies within the region.  Source
    boundary layers such as the census manzanas cover the whole municipality,
    and their areas beyond the region were never analysed.
    """
    return frame.geometry.representative_point().within(region)


def main():
    export = os.path.abspath(
        sys.argv[1] if len(sys.argv) > 1 else '/export/mexicali'
    )
    manifest = json.load(
        open(os.path.join(export, 'manifest.json'), encoding='utf-8')
    )
    indicators = json.load(
        open(os.path.join(export, 'indicators.json'), encoding='utf-8')
    )
    r, canonical_columns, linked_specs = region()
    records = dataset_records(r.config, linked_specs)
    analysed = study_region(r)
    os.makedirs(OUTPUTS, exist_ok=True)
    if os.path.exists(TARGET):
        os.remove(TARGET)

    # the dashboard's variables, in its own order
    order = []
    for scale in manifest['scales'].values():
        order += [c for c in scale['columns'] if c not in order]

    layers, weighted_at = {}, {}
    print(
        f'{"layer":26s} {"areas":>7s} {"with values":>11s}  geometry check'
        '  (areas outside the study region: dropped / of which had values)'
    )
    for layer, sources in LAYERS.items():
        reference = gpd.read_file(REFERENCE, layer=layer)
        reference['area_id'] = reference['area_id'].astype(str)
        inside = within_region(reference, analysed)
        frames, matched, share = [], 0, 0.0
        for key, table, id_column in sources:
            wanted = manifest['scales'][key]['columns']
            frame, weighted, missing = read_table(
                r, canonical_columns, table, id_column, wanted
            )
            if missing:
                raise SystemExit(f'{table}: not found: {missing[:10]}')
            for column in weighted:
                weighted_at.setdefault(column, set()).add(layer)
            n, part = check_geometry(r, table, id_column, reference)
            matched, share = matched + n, share + n * part
            frames.append(frame)
        values = pd.concat(frames)
        values = values[[c for c in order if c in values.columns]]
        # identifiers are checked against every reference area, before those
        # outside the study region are dropped
        unmatched = values.index.difference(reference['area_id'])
        share = share / max(matched, 1)
        if len(unmatched) or share < 0.99:
            raise SystemExit(
                f'{layer}: {len(unmatched)} areas with no reference area '
                f'(e.g. {list(unmatched[:5])}); {share:.1%} within the '
                'reference area of the same id'
            )
        outside = set(reference.loc[~inside, 'area_id'])
        dropped_values = values.index.isin(outside)
        reference = reference[inside.values].copy()
        values = values[~dropped_values]
        layers[layer] = (reference, values)
        print(
            f'{layer:26s} {len(reference):>7,} {len(values):>11,}  '
            f'{matched:,} matched, {share:.2%} within  '
            f'({len(outside):,} / {int(dropped_values.sum()):,})'
        )

    # A variable with no value at any scale is not delivered: the three GTFS
    # public transport variables, for instance, as Mexicali has no GTFS feed.
    empty = [
        c
        for c in order
        if not any(
            c in values and values[c].notna().any()
            for _, values in layers.values()
        )
    ]
    if empty:
        print(f'\nNo value at any scale, so not delivered: {empty}')
    order = [c for c in order if c not in empty]
    coverage = {}
    for layer, (reference, values) in layers.items():
        values = values[[c for c in order if c in values.columns]]
        out = reference[REFERENCE_COLUMNS + ['geometry']].merge(
            values, left_on='area_id', right_index=True, how='left'
        )
        out = gpd.GeoDataFrame(out, geometry='geometry', crs=CRS)
        out.to_file(TARGET, layer=layer, driver='GPKG')
        coverage[layer] = (len(out), values.notna().sum())

    families = {}
    for family in indicators['families']:
        for column in family['columns']:
            families.setdefault(column, family)
    themes = {
        family_id: theme['label']
        for theme in indicators['themes']
        for family_id in theme['families']
    }
    rows = []
    for variable in order:
        d = indicators['descriptions'].get(variable, {})
        family = families.get(variable, {})
        present = {
            layer: int(counts.get(variable, 0))
            for layer, (_, counts) in coverage.items()
            if counts.get(variable, 0) > 0
        }
        notes = []
        censored = indicators['censored'].get(variable)
        if censored:
            notes.append(
                f'Censored at {censored["distance"]:,} m: empty where the '
                f'nearest is further (then {censored["access"]} is 0)'
            )
        datasets = variable_datasets(variable, family, r.config, linked_specs)
        theme = themes.get(family.get('id'), {})
        rows.append(
            {
                'variable': variable,
                'description': d.get('en', ''),
                'units': d.get('units', ''),
                'statistic': d.get('statistic', ''),
                'scale': ', '.join(present),
                'source': '; '.join(
                    dict.fromkeys(records[k] for k in datasets if k in records),
                ),
                'description_es': d.get('es', ''),
                'category': d.get('category', ''),
                'theme': theme.get('en', '') if theme else '',
                'direction': d.get('direction', ''),
                'population_weighted_at': ', '.join(
                    layer
                    for layer in LAYERS
                    if layer in weighted_at.get(variable, ())
                ),
                'areas_with_value': '; '.join(
                    f'{layer} {n:,}/{coverage[layer][0]:,}'
                    for layer, n in present.items()
                ),
                'notes': '. '.join(notes),
            }
        )
    with open(DICTIONARY, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(
        f'\n{TARGET}\n{DICTIONARY}\n  {len(rows)} variables; values from '
        f'the {r.codename} database, built {date.today().isoformat()}'
    )


if __name__ == '__main__':
    sys.exit(main())

"""Walkability and thermal comfort columns at sample points (read only)."""
import sys

sys.path.insert(0, 'subprocesses')
import ghsci  # noqa: E402

r = ghsci.Region('data/MX/MX_Mexicali_2025_ULI.yml')
cols = r.get_df(
    "SELECT table_name, column_name FROM information_schema.columns "
    "WHERE table_schema='public' AND (column_name LIKE 'sp_walk_idx%' "
    "OR column_name LIKE 'sp_utci%' OR column_name LIKE "
    "'sp_walk_diversity_community%')",
)
print(cols.to_string())
for table, column in cols.itertuples(index=False):
    if not table.startswith(('sample_points', 'indicators_sample')):
        continue
    s = r.get_df(
        f'SELECT min("{column}") lo, percentile_cont(0.05) WITHIN GROUP '
        f'(ORDER BY "{column}") p5, avg("{column}") mean, '
        f'percentile_cont(0.95) WITHIN GROUP (ORDER BY "{column}") p95, '
        f'max("{column}") hi FROM "{table}"',
    )
    print(table, column, s.round(3).to_dict('records')[0])

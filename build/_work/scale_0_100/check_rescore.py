"""Compare the re-scored 0-100 ULI in the database with the prototype.

Read only.  Run in the container from process/.
"""
import sys
import warnings

sys.path.insert(0, 'subprocesses')
warnings.simplefilter('ignore')
import ghsci  # noqa: E402

r = ghsci.Region('data/MX/MX_Mexicali_2025_ULI.yml')
tables = r.get_df(
    "SELECT table_name FROM information_schema.columns "
    "WHERE column_name='index_uli'",
)['table_name'].tolist()
print(sorted(tables))
for table in sorted(tables):
    cols = r.get_df(
        "SELECT column_name FROM information_schema.columns "
        f"WHERE table_name='{table}' AND column_name IN "
        "('index_uli','pop_index_uli','index_uli_plain','index_uli_penalty','pop_est')",
    )
    names = set(cols['column_name']) if cols is not None else set()
    if 'index_uli' not in names and 'pop_index_uli' not in names:
        continue
    use = [c for c in ('index_uli', 'pop_index_uli', 'index_uli_plain', 'index_uli_penalty', 'pop_est') if c in names]
    d = r.get_df(f'SELECT {", ".join(use)} FROM "{table}"')
    line = f'{table:32} n={len(d):>7,}'
    for c in use:
        if c == 'pop_est':
            continue
        v = d[c].dropna()
        line += f' {c} mean {v.mean():6.2f} [{v.min():5.1f}, {v.max():5.1f}]'
    if 'pop_est' in d and 'index_uli' in d:
        x = d.dropna(subset=['index_uli', 'pop_est'])
        line += f' popw {(x.index_uli * x.pop_est).sum() / x.pop_est.sum():6.2f}'
    print(line)

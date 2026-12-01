import sys, warnings, time
sys.path.insert(0, 'subprocesses'); warnings.simplefilter('ignore')
import ghsci
r = ghsci.Region('data/MX/MX_Mexicali_2025_ULI.yml')
t = time.time()
r.composite_index()
print('elapsed', round(time.time() - t))
for table, w in (('indicators_grid', 'pop_est'),):
    d = r.get_df(f'SELECT index_uli, index_uli_plain, index_uli_penalty, {w} FROM {table}')
    d = d.dropna(subset=['index_uli'])
    print(table, 'pop-weighted', round((d.index_uli * d[w]).sum() / d[w].sum(), 2),
          'plain', round((d.index_uli_plain * d[w]).sum() / d[w].sum(), 2),
          'range', round(d.index_uli.min(), 1), round(d.index_uli.max(), 1))
print(r.get_df("SELECT * FROM information_schema.tables WHERE table_name LIKE 'indicators_%%'")['table_name'].tolist())

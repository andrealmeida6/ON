"""N.º de convites por NIF (sociedades 5…) em contratos BASE de 2025-2026 -> saida/convites_freq_2025_2026.csv"""
import os, re, zipfile, ijson, csv
from collections import Counter
AQUI = os.path.dirname(os.path.abspath(__file__)); n = Counter()
import sys; sys.path.insert(0, AQUI); from trabalho import BRUTOS   # dados brutos fora do repositório
for ano in (2025, 2026):
    with zipfile.ZipFile(os.path.join(BRUTOS, f'contratos{ano}.zip')) as zf, zf.open(zf.namelist()[0]) as fh:
        for c in ijson.items(fh, 'item', use_float=True):
            vis = set()
            for e in c.get('entidadesConvidadas') or []:
                v = ''
                if isinstance(e, dict): v = str(e.get('NIPCEntidade') or e.get('nifEntContrato') or '').strip()
                elif isinstance(e, str): m = re.match(r'\s*(5\d{8})', e); v = m.group(1) if m else ''
                if re.fullmatch(r'5\d{8}', v): vis.add(v)
            n.update(vis)
csv.writer(open(os.path.join(AQUI, 'saida', 'convites_freq_2025_2026.csv'), 'w')).writerows(sorted(n.items(), key=lambda x: -x[1]))
print(len(n))

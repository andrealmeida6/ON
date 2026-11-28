"""Catálogo de CPV (código e descrição em português) a partir de todos os contratos do Portal BASE.
Uso: python catalogo_cpv.py -> ../preventive-report/cpv.json  (dados públicos, dados.gov.pt)"""
import glob, json, os, re, zipfile
from collections import Counter, defaultdict
import ijson
AQUI = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, AQUI); from trabalho import BRUTOS   # dados brutos fora do repositório
desc = defaultdict(Counter)
for z in sorted(glob.glob(os.path.join(BRUTOS, 'contratos*.zip'))):
    with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as fh:
        for c in ijson.items(fh, 'item', use_float=True):
            for x in c.get('CPV') or []:
                cod = str((x or {}).get('cpvID') or '').strip(); d = str((x or {}).get('cpvdescricao') or '').strip()
                if re.fullmatch(r'\d{8}-\d', cod) and d: desc[cod][d] += 1
    print(os.path.basename(z), len(desc), flush=True)
cat = sorted([cod, d.most_common(1)[0][0]] for cod, d in desc.items())
out = os.path.join(AQUI, '..', 'preventive-report', 'cpv.json')
json.dump(cat, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('códigos CPV:', len(cat), '->', out, os.path.getsize(out), 'bytes')

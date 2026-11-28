"""Para os fornecedores de uma entidade (saida/base_<NIF>_fornecedores.csv): entidades adjudicantes com quem
contrataram em todo o Portal BASE (todos os anos), com n.º de contratos e valor. Dados reais, sem estimativas.
Uso: python entidades_por_fornecedor.py [NIF=500792887] -> saida/base_<NIF>_fornecedores_entidades.csv"""
import csv, glob, os, re, sys, zipfile
from collections import defaultdict
import ijson
NIF = sys.argv[1] if len(sys.argv) > 1 else '500792887'
AQUI = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, AQUI); from trabalho import BRUTOS   # dados brutos fora do repositório
forn = {r['NIF'] for r in csv.DictReader(open(os.path.join(AQUI, 'saida', f'base_{NIF}_fornecedores.csv'), encoding='utf-8-sig'), delimiter=';') if r['NIF']}
agg = defaultdict(lambda: [0, 0.0]); nomes = {}
for z in sorted(glob.glob(os.path.join(BRUTOS, 'contratos*.zip'))):
    with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as fh:
        for c in ijson.items(fh, 'item', use_float=True):
            adjs = [str((e or {}).get('nifEntContrato') or '').strip() for e in (c.get('adjudicatarios') or []) if isinstance(e, dict)]
            alvo = [a for a in adjs if a in forn]
            if not alvo: continue
            v = c.get('precoContratual') or 0
            for ent in c.get('adjudicante') or []:
                if not isinstance(ent, dict): continue
                en = str(ent.get('nifEntContrato') or '').strip(); nomes[en] = (ent.get('descEntContrato') or '').strip()
                for a in alvo:
                    k = agg[(a, en)]; k[0] += 1; k[1] += float(v or 0)
    print(os.path.basename(z), len(agg), flush=True)
out = os.path.join(AQUI, 'saida', f'base_{NIF}_fornecedores_entidades.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh, delimiter=';'); w.writerow(['fornecedor_nif', 'adjudicante_nif', 'adjudicante_nome', 'n_contratos', 'valor'])
    for (a, en), (n, v) in sorted(agg.items()): w.writerow([a, en, nomes.get(en, ''), n, round(v, 2)])
print('pares fornecedor-entidade:', len(agg), '->', out)

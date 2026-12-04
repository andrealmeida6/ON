"""Sociedades (NIF 5…) convidadas UMA só vez em 2025-2026, com o valor do contrato desse convite.
Uso: python convidados_uma_vez_valor.py [minimo=50000]
 -> saida/convidados_uma_vez_valor.csv (nif;valor;preco_base;adjudicataria) e saida/nifs_convidados_eq1_ge<minimo>.txt"""
import os, re, sys, zipfile, ijson, csv
from collections import defaultdict
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI); from trabalho import BRUTOS
MIN = float(sys.argv[1]) if len(sys.argv) > 1 else 50000
def num(v):
    try: return float(v or 0)          # o BASE usa ponto decimal ('15525.0')
    except (TypeError, ValueError): return 0.0
def nifs(lista):
    for e in lista or []:
        v = ''
        if isinstance(e, dict): v = str(e.get('NIPCEntidade') or e.get('nifEntContrato') or '').strip()
        elif isinstance(e, str): m = re.match(r'\s*(5\d{8})', e); v = m.group(1) if m else ''
        if re.fullmatch(r'5\d{8}', v): yield v
conv = defaultdict(list)
for ano in (2025, 2026):
    with zipfile.ZipFile(os.path.join(BRUTOS, f'contratos{ano}.zip')) as zf, zf.open(zf.namelist()[0]) as fh:
        for c in ijson.items(fh, 'item', use_float=True):
            vis = set(nifs(c.get('entidadesConvidadas')))
            if not vis: continue
            adj = set(nifs(c.get('adjudicatarios')))
            v, pb = num(c.get('precoContratual')), num(c.get('precoBaseProcedimento'))
            for n in vis: conv[n].append((v, pb, n in adj))
um = {n: l[0] for n, l in conv.items() if len(l) == 1}
with open(os.path.join(AQUI, 'saida', 'convidados_uma_vez_valor.csv'), 'w', newline='') as f:
    w = csv.writer(f, delimiter=';'); w.writerow(['nif', 'valor', 'preco_base', 'adjudicataria'])
    for n, (v, pb, a) in sorted(um.items()): w.writerow([n, v, pb, int(a)])
sel = sorted(n for n, (v, pb, a) in um.items() if max(v, pb) >= MIN)
open(os.path.join(AQUI, 'saida', f'nifs_convidados_eq1_ge{int(MIN)}.txt'), 'w').write('\n'.join(sel))
print('convidadas uma vez:', len(um))
for lim in (20000, 50000, 75000, 100000, 221000):
    s = [n for n, (v, pb, a) in um.items() if max(v, pb) >= lim]
    print(f'  contrato >= {lim}: {len(s)} | das quais ganharam: {sum(um[n][2] for n in s)}')

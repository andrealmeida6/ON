"""Fornecedores e convidados (NIF de sociedade, 5…) em contratos BASE de um intervalo de anos, todas as entidades.
Uso: python contar_fornecedores_nacionais.py 2024 2026   -> saida/nifs_nacionais_<ini>_<fim>.txt"""
import glob, os, re, sys, zipfile, ijson
ini, fim = int(sys.argv[1]), int(sys.argv[2])
AQUI = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, AQUI); from trabalho import BRUTOS   # dados brutos fora do repositório
adj, conv = set(), set()
def nifs(lista, chaves):
    for e in lista or []:
        if isinstance(e, dict):
            for k in chaves:
                v = str(e.get(k) or '').strip()
                if re.fullmatch(r'5\d{8}', v): yield v
        elif isinstance(e, str):
            m = re.match(r'\s*(5\d{8})', e)
            if m: yield m.group(1)
for ano in range(ini, fim + 1):
    z = os.path.join(BRUTOS, f'contratos{ano}.zip')
    with zipfile.ZipFile(z) as zf, zf.open(zf.namelist()[0]) as fh:
        n = 0
        for c in ijson.items(fh, 'item', use_float=True):
            n += 1
            adj.update(nifs(c.get('adjudicatarios'), ['nifEntContrato']))
            conv.update(nifs(c.get('entidadesConvidadas'), ['NIPCEntidade', 'nifEntContrato']))
            conv.update(nifs(c.get('concorrentes'), []))
    print(f'{ano}: {n} contratos | acumulado adjudicatários {len(adj)} | convidados/concorrentes {len(conv)}', flush=True)
todos = adj | conv
out = os.path.join(AQUI, 'saida', f'nifs_nacionais_{ini}_{fim}.txt')
open(out, 'w').write('\n'.join(sorted(todos)))
print('adjudicatários:', len(adj), '| convidados/concorrentes:', len(conv), '| total distinto:', len(todos), '->', out)

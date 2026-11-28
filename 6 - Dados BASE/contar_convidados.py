"""Entidades convidadas (NIF de sociedade, 5…) em contratos BASE, todas as entidades adjudicantes, por ano.
Uso: python contar_convidados.py 2022 2026  -> saida/nifs_convidados_<ano>.txt (um ficheiro por ano)"""
import os, re, sys, zipfile, ijson
ini, fim = int(sys.argv[1]), int(sys.argv[2])
AQUI = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, AQUI); from trabalho import BRUTOS   # dados brutos fora do repositório
for ano in range(ini, fim + 1):
    conv = set()
    with zipfile.ZipFile(os.path.join(BRUTOS, f'contratos{ano}.zip')) as zf, zf.open(zf.namelist()[0]) as fh:
        for c in ijson.items(fh, 'item', use_float=True):
            for e in c.get('entidadesConvidadas') or []:
                if isinstance(e, dict):
                    for k in ('NIPCEntidade', 'nifEntContrato'):
                        v = str(e.get(k) or '').strip()
                        if re.fullmatch(r'5\d{8}', v): conv.add(v)
                elif isinstance(e, str):
                    m = re.match(r'\s*(5\d{8})', e)
                    if m: conv.add(m.group(1))
    open(os.path.join(AQUI, 'saida', f'nifs_convidados_{ano}.txt'), 'w').write('\n'.join(sorted(conv)))
    print(ano, len(conv), flush=True)

"""Descarrega os ficheiros anuais do Portal BASE (dados.gov.pt, IMPIC, domínio público) para a pasta de trabalho.

Uso: python descarregar_base.py [ano_inicial=2012]        (pasta: trabalho.BRUTOS, fora do repositório)
     python descarregar_base.py --limpar                  apaga a pasta de trabalho no fim
Usa a API do dados.gov.pt para obter os endereços atuais (mudam a cada publicação do IMPIC).
"""
import os, re, shutil, sys, urllib.request, json
from trabalho import BRUTOS
CONJUNTOS = ["contratos-publicos-portal-base-impic-contratos-de-2012-a-2026",
             "contratos-publicos-portal-base-impic-anuncios-de-2012-a-2026",
             "contratos-publicos-portal-base-impic-modificacoes-contratuais-de-2012-a-2026",
             "contratos-publicos-portal-base-impic-entidades"]
if "--limpar" in sys.argv:
    if os.path.isdir(BRUTOS): shutil.rmtree(BRUTOS); print("apagado:", BRUTOS)
    sys.exit(0)
ini = int(next((a for a in sys.argv[1:] if a.isdigit()), 2012))
os.makedirs(BRUTOS, exist_ok=True)
pedir = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "portal-base-dados"}), timeout=120)
for slug in CONJUNTOS:
    d = json.load(pedir(f"https://dados.gov.pt/api/1/datasets/{slug}/"))
    for r in d["resources"]:
        nome = r["title"].strip(); m = re.search(r"(\d{4})", nome)
        if not re.fullmatch(r"(contratos\d{4}\.zip|anuncios\d{4}\.xlsx|modcontra\d{4}\.xlsx|entidades\.xlsx)", nome): continue
        if m and int(m.group(1)) < ini: continue
        destino = os.path.join(BRUTOS, nome)
        with pedir(r["url"]) as resp, open(destino + ".parte", "wb") as f: shutil.copyfileobj(resp, f, 1 << 20)
        os.replace(destino + ".parte", destino); print(nome, os.path.getsize(destino), flush=True)
print("FIM ->", BRUTOS)

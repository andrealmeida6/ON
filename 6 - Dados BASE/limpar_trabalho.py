"""Lista e, com --limpar, apaga os dados de trabalho regeneráveis deste projeto (fora do repositório).

Uso: python limpar_trabalho.py            só mostra o que existe e o tamanho
     python limpar_trabalho.py --limpar   apaga

Apaga: dados brutos do Portal BASE (trabalho.BRUTOS; regenerar com descarregar_base.py), capturas e PDF
dos testes (~/sabi-browser/testes/*.png|*.pdf), logs de processamento. NÃO apaga: o perfil do browser
SABI (sessão), os ficheiros SABI exportados (5 - Dados SABI/*.txt: dados licenciados, só se refazem
gastando quota) nem nada versionado.
"""
import glob, os, shutil, subprocess, sys
from trabalho import BRUTOS
AQUI = os.path.dirname(os.path.abspath(__file__))
H = os.path.expanduser("~")
alvos = [BRUTOS, os.path.dirname(BRUTOS) if os.path.basename(os.path.dirname(BRUTOS)) == "trabalho-base" else None,
         os.path.join(AQUI, "processar.log")] + glob.glob(os.path.join(H, "sabi-browser/testes/*.png")) + glob.glob(os.path.join(H, "sabi-browser/testes/*.pdf"))
alvos = [a for a in dict.fromkeys(alvos) if a and os.path.exists(a)]
tam = lambda p: subprocess.run(["du", "-sh", p], capture_output=True, text=True).stdout.split("\t")[0]
for a in alvos: print(f"{tam(a):>6}  {a}")
if not alvos: print("nada para limpar")
if "--limpar" in sys.argv:
    for a in alvos:
        if not os.path.exists(a): continue
        shutil.rmtree(a) if os.path.isdir(a) else os.remove(a); print("apagado:", a)

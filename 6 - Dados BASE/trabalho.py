"""Pasta de trabalho dos dados brutos do Portal BASE, FORA do repositório.

Por omissão ~/trabalho-base/brutos; muda-se com a variável BASE_BRUTOS (o GitHub Actions usa uma pasta do runner).
Os scripts deste diretório importam BRUTOS daqui.
"""
import os
BRUTOS = os.environ.get("BASE_BRUTOS") or os.path.expanduser("~/trabalho-base/brutos")

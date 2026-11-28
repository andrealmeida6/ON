# SABI: convidados do Portal BASE (28/11/2026)

Verificação dos dados SABI e alargamento da base às entidades convidadas em contratos públicos (todas as entidades adjudicantes, sociedades com NIF 5…).

## Atualidade

- Base SABI: lote de 14/11/2026, o último publicado pelo SABI à data. Sem alterações publicadas desde 15/11 (lote de 21/11 ainda por publicar).
- 448 empresas ativas têm as últimas contas anteriores a 2024. É o que o SABI tem para elas.

## Convidados em falta na base

| Convidadas em contratos BASE | Total | Já na base | Em falta | Em falta e ativas no SABI |
| --- | --- | --- | --- | --- |
| 2026 | 22 628 | 3 290 | 19 338 | 17 333 |
| 2024-2026 | 42 889 | 4 757 | 38 132 | 33 460 |

Por n.º de convites em 2025-2026 (em falta):

| Convites | Em falta | Ativas no SABI |
| --- | --- | --- |
| 10 ou mais | 1 921 | 1 820 |
| 5 ou mais | 5 128 | 4 788 |
| 3 ou mais | 9 684 | 8 927 |
| 2 a 4 | 10 298 | (não contado) |
| 1 | 15 177 | (contagem interrompida: falta de memória no Codespace) |

## Exportado e carregado

- Ativas com 5 ou mais convites: 4 788 empresas (`PT_Empresas_<Tipo>_20261114_p05.txt`, Empresa, Administradores e Acionistas), sem recusa de quota.
- Supabase `sabi.empresas`: 19 029 empresas, 18 873 ativas. A lista de fornecedores do Preventive Report mostra só as ativas.

## Ficheiros

- Listas de NIF: `6 - Dados BASE/saida/nifs_convidados_*.txt` e `convites_freq_2025_2026.csv` (dados públicos).
- Os ficheiros exportados do SABI são licenciados e não estão no repositório.
- Para refazer as listas: `python descarregar_base.py`, depois `contar_convidados.py 2020 2026` e `contar_convites_freq.py` (em `6 - Dados BASE/`, ou pelo workflow "Portal BASE (semanal)").

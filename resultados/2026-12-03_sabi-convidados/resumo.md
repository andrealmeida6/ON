# SABI: atualização do lote de 28/11 e convidados de 1 a 4 convites (03/12/2026)

## Lote novo do SABI

O SABI publicou o lote de 28/11/2026 (55 062 alterações em Espanha e Portugal). `atualizar.js` encontrou:
- 32 empresas novas no universo a partir de 5 M€;
- 1 290 empresas da base com alterações (estado, contas, gerência ou sócios).

Exportadas e carregadas (`PT_Empresas_<Tipo>_20261128.txt`): Empresa 1 322, Administradores 8 053 e Acionistas 3 349 linhas. Com esta atualização, 14 empresas deixaram de estar ativas.

## Convidados do Portal BASE (dados de 30/11, convites em 2025-2026)

| Convites | Em falta na base | Encontradas no SABI | Ativas | Resultado |
| --- | --- | --- | --- | --- |
| 2 a 4 | 10 377 | 9 668 | 9 330 | Exportadas (`_20261128_p02`): Empresa 9 330, Administradores 21 916, Acionistas 17 967 linhas |
| 1 | 15 208 | 14 065 | 13 168 | **Recusada pelo SABI**: "This export is not allowed (limit is reached)" |

Não se dividiu a exportação recusada (regra: não contornar a quota).

## Supabase

`sabi.empresas`: 28 387 empresas, das quais 28 221 ativas (antes: 19 029 e 18 873). A lista de fornecedores do Preventive Report mostra as ativas e responde em cerca de 0,1 s. A cache `incm.cache_dados` foi atualizada.

## Quota observada

- 26/11: recusada uma exportação de 13 470 empresas (depois de 3 × 4 693).
- 28/11: passaram 3 × 4 788.
- 03/12: passaram 3 × 1 322 e 3 × 9 330 (31 956 empresas exportadas no total); a seguinte, de 13 168, foi recusada.

A quota parece acumulada por período e contar cada formato exportado. O valor e o período só a Informa ou o gestor da conta os podem dizer.

## Listas

`6 - Dados BASE/saida/nifs_convidados_2a4_em_falta.txt` e `nifs_convidados_eq1_em_falta.txt` (dados públicos). Os ficheiros exportados do SABI são licenciados e não estão no repositório.

# SABI: revisão do processo e convidadas uma vez em contratos a partir de 50 000 € (04/12/2026)

## Extração

- Critério: sociedades convidadas uma só vez em 2025-2026, em que o contrato desse convite tem preço contratual ou preço base a partir de 50 000 € (`6 - Dados BASE/convidados_uma_vez_valor.py`).
- 3 880 entidades; 305 já estavam na base; das 3 575 em falta, 3 318 existem no SABI e 3 106 estão ativas.
- Exportadas as 3 106 ativas (`PT_Empresas_<Tipo>_20261128_p03.txt`: Empresa 3 106, Administradores 6 844, Acionistas 5 821 linhas), sem recusa.
- Supabase `sabi.empresas`: 31 493 empresas, 31 327 ativas.
- Outros cortes contados, sem exportar: contrato a partir de 20 000 €: 9 024; 75 000 €: 997; 100 000 €: 692. Por volume de negócios no SABI (das 13 168 ativas convidadas uma vez): a partir de 50 mil EUR 11 569; a partir de 1 M€ 2 649.

## Limite do SABI: o que os dados mostram

| Data | Exportação (empresas por formato) | Resultado |
| --- | --- | --- |
| 26/11 | 13 470 | recusada |
| 26/11 | 4 693, 8 777, 761 | passaram |
| 28/11 | 4 788 | passou |
| 03/12 | 1 322, 9 330 | passaram |
| 03/12 | 13 168 | recusada |
| 04/12 | 3 106 | passou |

Todas as recusas foram de exportações acima de 13 000 empresas; todas as que tinham até 9 330 passaram, mesmo em dias com mais de 40 000 empresas exportadas no total. O padrão aponta para um limite por exportação entre 9 330 e 13 168 empresas (provavelmente por número de células), e não para uma quota acumulada. É uma hipótese a confirmar com a Informa.

## Erros e melhorias

Corrigido:
- `atualizar.js` dependia dos CSV locais (fora do git) para saber que empresas já temos; passa a ler a base do Supabase (`lerBaseSupabase`), com os CSV como recurso.
- `carregar.py`: percentagens "WO" (detida a 100%) e ">50,0" ficavam vazias; passam a 100 e 50.
- Workflow semanal: passa a gerar também a lista deste corte.

Verificado sem erros: NIF válidos, sem gerência ou sócios órfãos, formatos numéricos e datas, 14 empresas sem dados financeiros e 10 sem CAE (assim vêm do SABI).

Por fazer (propostas):
1. Atualização semanal mais económica: exportar gerência e sócios só das empresas em que esses dados mudaram (o SABI separa "dados de propriedade atualizados"), em vez dos três formatos para todas as alteradas.
2. Gerência ou sócios que desaparecem por completo de uma empresa não são apagados (a substituição é por NIF presente no ficheiro). Caso raro.
3. `sabi.lotes`: 6 lotes antigos marcados como não concluídos (só a marca; os dados estão carregados). Correr `update sabi.lotes set concluido = true where not concluido;`.
4. `incm.sessoes`: 102 sessões expiradas por limpar.

## Convidadas uma vez em contratos a partir de 20 000 € (04/12/2026, decisão do André)

- Critério alargado de 50 000 € para 20 000 €: 9 024 entidades, 3 765 já na base, 5 259 em falta, das quais 4 153 ativas no SABI.
- Exportadas as 4 153 numa única exportação por formato (`PT_Empresas_<Tipo>_20261128_p04.txt`: Empresa 4 153, Administradores 9 309, Acionistas 8 135 linhas), sem recusa.
- Supabase `sabi.empresas`: 35 646 empresas, 35 480 ativas.
- Ficam de fora, por decisão, as convidadas uma só vez em contratos abaixo de 20 000 € (cerca de 7 000 em falta). A lista completa recusada pelo SABI não foi dividida em partes.

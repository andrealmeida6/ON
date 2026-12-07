# SABI Informa: extração de dados de empresas portuguesas

Última atualização: 26/11/2026

## Subscrição (conta KPMG)

- Acesso a todas as empresas de Espanha e Portugal (Grandes empresas, Todas as empresas, Espanha, Portugal).
- Não incluído: API, Excel Add-in, PowerPoint Add-in, Acesso Marketing, Documentos originais, Solidez Financeira, Notícias, Fusões e aquisições, Maps.
- Entrada por IP (`sabi.informa.es/IP`) só funciona a partir da rede autorizada. Login com utilizador e password funciona a partir do Codespace.
- **Limite de exportação: 15.151 empresas por exportação** (igual em xlsx, xls, txt e xml, com a lista atual).

## Universo Portugal

| Passo | Critério | Empresas |
| --- | --- | --- |
| 1 | País/Região: Portugal | 964.482 |
| 2 | Estado (Portugal): Ativa | 471.937 |

As 471.937 ativas precisariam de cerca de 32 exportações. Exportar o universo completo em blocos equivale a descarregar a base de dados, o que os termos da BvD/Informa não permitem. Para o universo completo, o caminho é uma entrega de dados (data feed) contratada com a Informa.

## Atualizações incrementais

- O SABI Informa é atualizado **semanalmente** (não diariamente).
- Critério "Relatórios atualizados" permite selecionar empresas alteradas desde a semana passada, 2 semanas, 1/2/3/6 meses ou uma data: nome, morada, localidade, telefone, estado, NIF, forma legal, novas contas anuais, administradores/gerentes, conselho de administração, CEO. Tem ainda os separadores "Dados de propriedade actualizados" e "Novas empresas".
- Teste a 26/11/2026: Portugal + Ativa + todas as alterações "Since last week" = **3.608 empresas**, o que cabe numa única exportação (limite 15.151).

### Calendário das atualizações (medido a 26/11/2026)

Contagem de empresas (Espanha + Portugal, todas as alterações) com "Relatórios atualizados: From <data>":

| From | Empresas | Lote incluído |
| --- | --- | --- |
| 15/11 a 26/11 | 0 | nenhum |
| 09/11 a 14/11 | 47.559 | lote de sáb. 14/11 |
| 07/11 | 67.711 | + lote de sáb. 07/11 (20.152) |
| 29/10 a 31/10 | 106.324 | + lote de sáb. 31/10 (38.613) |
| 22/10 a 24/10 | 258.882 | + lote de sáb. 24/10 (152.558) |

Conclusões:
- As alterações chegam em **lotes semanais com data de sábado**.
- O rodapé da plataforma indica "Última actualização de dados: 26/11/2026" (quinta-feira), mas o lote mais recente disponível é o de sáb. 14/11: há **cerca de 12 dias** entre a data do lote e a sua publicação.
- "Since last week" devolve exatamente o último lote (47.559; 3.608 em Portugal ativas).
- Falta confirmar o dia da publicação: na quinta 03/12, verificar se o rodapé passa a 03/12 e se "From 15/11" deixa de dar 0 (lote de 21/11).

Regra de extração: guardar a data do último lote processado (marca d'água) e pedir "From <marca + 1 dia>". Hoje a marca é 14/11, por isso a próxima extração é "From 15/11" e só traz o lote seguinte. Não há buracos nem repetições, mesmo que uma semana falhe. Correr à sexta-feira, depois da publicação de quinta.

Modelo proposto: base inicial no nosso lado (universo filtrado ou entrega da Informa) e, uma vez por semana, exportação das alterações e novas empresas, importadas com upsert por NIF. A exportação semanal é feita por uma pessoa no SABI (pesquisa guardada, poucos minutos); a automação fica do nosso lado (importação e upsert), não no SABI. Confirmar no contrato os direitos de armazenamento local.

## Campos obrigatórios (validados no SABI a 26/11/2026)

Validados no seletor de colunas e na ficha da KPMG & Associados (NIF 502161078).

| Campo pedido | Campo SABI | Validação |
| --- | --- | --- |
| Denominação | Nome | OK |
| NIF | N.º de contribuinte | OK |
| Data de constituição | Data de constituição | OK (21/03/1989) |
| Concelho / sede | Morada, Código postal, Localidade, Concelho, Distrito | OK |
| Objeto social | Descrição da Actividade | OK: igual ao "Objeto social" do relatório e-Informa (texto curto) |
| CAE principal e secundários | CAE Rev.4 principal e secundárias (também Rev.3) | OK (69202; 69201, 70200) |
| Sócios/acionistas com % | Accionista: Nome, Tipo (C empresa / I pessoa), N.º BvD, % direta, % total | Parcial: na KPMG a informação é de 12/2013 e as pessoas singulares não têm % |
| Gerentes e administradores | Directors & Managers: nome, cargo, órgão, datas de nomeação e de saída | OK (10 membros do CA) |
| Identificador único da pessoa | UCI (Identificador de contacto BvD, ex.: P183591146) | OK como identificador único; **não é o NIF** da pessoa |
| Identificador do acionista empresa | N.º BvD = "PT" + NIF | OK |
| Beneficiário efetivo (RCBE) | Não existe nesta subscrição | **Não**; aproximação: proprietário final global/doméstico e % total |
| Participações indiretas | Accionista - Percentagem total; proprietário final | Parcial (% total muitas vezes "n.d.") |
| Volume de negócios, 3 anos | Volume de Negócios, último ano, -1 e -2 | OK (2025: 83.812.626 €; 2024: 79.923.294 €) |
| N.º de empregados, 3 anos | Número de empregados, último ano, -1 e -2 | OK (2025: 833; 2024: 809) |

## Formatos de lista e ficheiros CSV (criados a 26/11/2026)

Formatos gravados no SABI (Listas guardadas), testados com a KPMG (NIF 502161078):

| Formato SABI | Ficheiro | Linhas | Colunas principais |
| --- | --- | --- | --- |
| PT Empresas - Empresa | `PT_Empresas_Empresa_*.txt` | 1 por empresa | NIF, BvD ID, nome, morada, CP, localidade, concelho, distrito, forma jurídica, capital social (€), data de constituição, estado, último ano disponível, CAE Rev.4 principal e secundárias (separadas por `;`), descrição da atividade, volume de negócios e n.º de empregados (último ano, -1, -2), proprietário final global e doméstico |
| PT Empresas - Administradores | `PT_Empresas_Administradores_*.txt` | 1 por cargo | NIF, BvD ID, nome completo, UCI, cargo, data de nomeação, data de saída, atual/anterior |
| PT Empresas - Acionistas | `PT_Empresas_Acionistas_*.txt` | 1 por acionista | NIF, BvD ID, acionista (nome, ID BvD, tipo, país), % direta, % total, fonte, data da informação, também gestor |

Características dos ficheiros:
- Texto UTF-16 LE, separador `|`, campos entre aspas, fim de linha CRLF, números sem separador de milhares.
- Primeira coluna `Mark` e coluna `Nome` (empresa) acrescentadas pelo SABI; ignorar `Mark`.
- Anos relativos ("Último ano dísp.", "Ano - 1", "Ano - 2"): o ano real obtém-se de "Último Ano Disponível".
- Percentagens com vírgula decimal ("99,20"); valores em falta como `n.d.` ou `-`.
- Administradores: o formato está configurado para "All members", membros atuais (inclui direção executiva; filtrar por cargo no Power BI se for preciso).

Pasta no repositório: `5 - Dados SABI/` (testes em `teste/`). Mais tarde passa para uma pasta SharePoint com a mesma estrutura.

Exportação: `node ~/sabi-browser/exportar.js <NIFs> <empresa|administradores|acionistas> <nome> <pasta>` faz a pesquisa por NIF, abre o diálogo de exportação com os parâmetros acima e grava o ficheiro na pasta. Só é usado em sessões acompanhadas, não agendado.

## Extração das maiores empresas (26/11/2026)

- Pesquisa: Portugal + Ativa + Volume de Negócios (último ano disponível) >= 5.000 milhares de EUR = **13.470 empresas** (dentro do limite de 15.151 por exportação).
- Primeira exportação (formato "PT Empresas - Empresa", CSV) **recusada pelo SABI**: o ficheiro devolvido diz "This export is not allowed (limit is reached)."
- A mensagem "Pode exportar um máximo de 15.151 empresas" só aparece quando a lista passa esse valor; não indica a quota acumulada da conta.
- Conclusão: além do limite por exportação, a conta tem uma **quota acumulada de exportação** (por período e/ou partilhada pelos utilizadores da KPMG), que foi atingida. Os testes anteriores (3 ficheiros de 1 empresa) não explicam o consumo.
- Ação: não insistir nem partir em pedaços mais pequenos; pedir ao gestor da conta / Informa o valor da quota, o período e o consumo atual.
- Teste a seguir: exportação de 5 empresas (KPMG, Via Directa, IGFSS, Petrogal, EDP) **funcionou** (`teste/PT_Empresas_Empresa_teste5.txt`). A quota não está esgotada; o que resta fica entre 5 e 13.470 empresas. Não descobrir o valor por tentativa e erro (cada tentativa gasta quota).
- Nota: seguradoras (ex.: Via Directa) não têm "Volume de Negócios" no formato global; ficam com o campo vazio.

### Primeira carga: volume de negócios >= 15 M€ (26/11/2026)

Contagens (Portugal + Ativa + volume de negócios do último ano): >= 5 M€ = 13.470; >= 15 M€ = 4.693; >= 20 M€ = 3.566.

Exportado o universo **>= 15 M€ (4.693 empresas)**, lote 20261114, em `5 - Dados SABI/`:

| Ficheiro | Linhas | NIF distintos | Tamanho |
| --- | --- | --- | --- |
| `PT_Empresas_Empresa_20261114.txt` | 4.693 | 4.693 | 9,7 MB |
| `PT_Empresas_Administradores_20261114.txt` | 35.316 | 4.693 | 11,5 MB |
| `PT_Empresas_Acionistas_20261114.txt` | 12.825 | 4.693 | 5,1 MB |

Preenchimento no ficheiro Empresa: CAE principal 99,8%; CAE secundárias 79%; volume de negócios 100% (último ano), 99,7% (-1), 98,6% (-2); empregados 99,9%; proprietário final 86%. "Estado detalhado" e "Data da Situação Actual" vêm sempre vazios (podem sair do formato).

As três exportações passaram; a quota restante continua desconhecida.

### Universo alargado a >= 5 M€ e script de atualização (26/11/2026)

Universo acordado: **Portugal + Ativa + volume de negócios (último ano) >= 5 M€ = 13.470 empresas**. Sem corte de volume, a parte "empresas novas" seria a base inteira (≈467 mil), por isso o corte fica.

`~/sabi-browser/atualizar.js <pasta> [mínimo] [--exportar]` (com `lib-sabi.js`):
1. Lê os CSV `PT_Empresas_Empresa_*` da pasta: NIF já extraídos e data do último lote.
2. No SABI monta: (1) Portugal, (2) Ativa, (3) volume de negócios >= mínimo, (4) NIF já extraídos, (5) relatórios atualizados desde último lote + 1 dia; procura o lote novo (sábados com alterações publicadas).
3. Conta NOVAS = `1 E 2 E 3 E NÃO 4`, ALTERADAS = `1 E 2 E 3 E 4 E 5`, a exportar = `1 E 2 E 3 E (NÃO 4 OU 5)` (confirma que é a soma).
4. Sem `--exportar` só conta. Com `--exportar` e no máximo 15.151 empresas, exporta os três formatos com o nome do lote novo (ou `_pNN` do mesmo lote se só houver novas) e para à primeira recusa.

Primeira execução: novas 8.777, alteradas 0 (lote de 21/11 ainda não publicado). Exportado `PT_Empresas_<Tipo>_20261114_p02.txt`: Empresa 8.777 linhas; Administradores 40.038; Acionistas 21.275. Sem sobreposição com a parte 1: **13.470 empresas no total**.

## Supabase (projeto CCP)

- Projeto `liaaiosykesmmfrvausv`, região eu-west-1 (Irlanda). Esquema `sabi` com RLS ativo, sem políticas e sem permissões para `anon`/`authenticated` (só a ligação de serviço acede).
- Tabelas: `lotes`, `empresas`, `empresas_historico`, `empresas_financeiro`, `administradores`, `acionistas` (+ `config`, sem uso).
- Carregamento: `5 - Dados SABI/supabase/carregar.py <pasta>` com o Codespaces secret `SUPABASE_DB_URL` (Session pooler). Cada ficheiro é carregado uma vez; empresas e financeiro só são atualizados por lotes iguais ou mais recentes; administradores e acionistas substituem o conjunto anterior do NIF.
- Carga de 26/11/2026: 13.470 empresas, 40.100 linhas de financeiro, 75.354 administradores, 34.100 acionistas, 6 ficheiros. Verificado: KPMG, volume de negócios 2025 = 83.812.626 €.
- Rotina semanal: `node atualizar.js <pasta> 5000 --exportar` e depois `python3 carregar.py <pasta>`.
- 26/11/2026: acrescentados os fornecedores da INCM vindos do Portal BASE (lista de NIF, qualquer dimensão): `_p03`, 761 empresas, 2.169 cargos, 1.483 acionistas; total na base 14.231 empresas. O `atualizar.js` passou a procurar alterações em todas as empresas já extraídas (`4 E 5`) e novas entradas só no universo >= 5 M€. Ver `base-contratos-incm.md`.

## Modelo Power Query

`5 - Dados SABI/powerquery/modelo-sabi.pq` lê todos os ficheiros `PT_Empresas_<Tipo>_<AAAAMMDD>[_pNN].txt` da pasta (local ou SharePoint) e cria:
- `Empresas` (versão mais recente por NIF) e `Empresas_Historico` (todas as versões, com data do lote);
- `Empresas_Financeiro` (NIF x ano: volume de negócios e empregados, ano real calculado a partir do último ano disponível);
- `Administradores` e `Acionistas` (por NIF, o conjunto do lote mais recente; acionistas com NIF quando o ID BvD é "PT" + NIF);
- `Lotes` (ficheiros carregados, linhas, marca d'água e data da próxima extração semanal).

Ficheiros com outro nome (ex.: `_teste`) são ignorados.

Limites acordados: extrair só universos definidos (carteira de NIF ou filtro que caiba em poucas exportações); não extrair a base completa em blocos nem agendar exportações automáticas no SABI. Para o universo completo: entrega de dados contratada à Informa.

## Relatório de referência

Referência: "Relatório Completo" de 22/01/2026 (`Completo_502161078_22012026.pdf`, 39 páginas). É um relatório do **e-Informa (Informa D&B)**, outro produto, não do SABI. Mapeamento com os campos que esta subscrição SABI deixa exportar (seletor de colunas, 26/11/2026):

| Secção do relatório | No SABI | Notas |
| --- | --- | --- |
| Cabeçalho: nome, NIF, morada, telefone, email, website | Sim | Também nomes e moradas anteriores, coordenadas |
| Atividade: CAE, objeto social, antiguidade | Sim | CAE Rev.3/Rev.4 principal e secundárias, descrição da atividade; antiguidade calculada |
| Empregados e pessoas ao serviço (horas, género, tempo completo/parcial) | Sim | Distribuição de empregados Portugal (dados IES) |
| Estrutura legal: forma jurídica, capital social, data de constituição, estado | Sim | Inclui estado detalhado e data da situação |
| Governance: administração, cargos, datas de nomeação | Sim | Directors & Managers (atuais e anteriores) |
| Participações e acionistas | Sim | Acionistas, proprietário final, participadas, sucursais |
| Auditor / certificação | Parcial | Nome e data de nomeação do auditor, honorários; não tem o texto da CLC |
| Balanço, demonstração de resultados, vários anos | Sim | Formato detalhado Portugal (SNC/NIC/POC) |
| Rácios (endividamento, liquidez, rentabilidade) | Sim | Rácios Portugal; os restantes calculados no Power BI |
| Prazos médios de pagamento e recebimento | Calculado | A partir de clientes, fornecedores, vendas e compras |
| Comparação setorial (média do setor) | Calculado | Médias por CAE no Power BI: exige um universo largo do setor |
| Importa/exporta | Parcial | Indicador importador/exportador; não tem a distribuição geográfica das vendas |
| Subsídios | Parcial | Government grants |
| Incidentes judiciais | Parcial | Contagem de incidentes publicados (último ano e 3 anos); sem o detalhe dos processos |
| Alterações nos últimos 12 meses | Calculado | A partir do histórico das extrações semanais |
| Risco de failure, delinquency, Paydex, limite de crédito, experiências de pagamento | **Não** | Scores proprietários Informa D&B (e-Informa / D&B) |
| Situação contributiva, lista pública de execuções, PER/insolvência em detalhe | **Não** | e-Informa |
| Contratos públicos e concursos | **Não** | Fonte pública alternativa: dados abertos do Portal BASE |
| Certificações, prémios, atos societários | **Não** | Atos societários: publicações do Ministério da Justiça |
| Fluxos de caixa, FSE detalhado, anexo IES | Por confirmar | Verificar no formato detalhado Portugal |

Estrutura de exportação proposta (um CSV por tema, todos com NIF e data do lote): `empresas` (1 linha por empresa), `financeiro` (anos em colunas no SABI, passados a linhas no Power Query), `administradores`, `acionistas`, `participadas`.

## Plano

1. Fechar o filtro com o André: ativas + com contas publicadas recentes, e eventualmente um mínimo de dimensão (volume de negócios ou funcionários), até um número que caiba em poucas exportações.
2. Definir o formato da lista (colunas): NIF, nome, estado, forma jurídica, data de constituição, morada, código postal, concelho, distrito, CAE principal, contactos, volume de negócios, resultado líquido, ativo, funcionários (últimos 3 anos).
3. Guardar a pesquisa e o formato da lista no SABI para repetir.
4. Exportar pelo diálogo normal e importar para Dataverse com chave por NIF.
5. Se for preciso o universo completo ou atualização automática: pedir proposta de data feed ou API à Informa.

## Ferramentas no Codespace

Browser remoto em `~/sabi-browser/` (fora do repositório): `start-browser.sh` arranca o browser e o noVNC (porta 6080); `login.js` faz login com os Codespaces secrets `SABI_USER` e `SABI_PASS`.

### Verificação e convidados do Portal BASE (28/11/2026)

- **Atualidade:** `atualizar.js` (só contagem) não encontrou alterações publicadas desde 15/11/2026; o lote de 21/11 ainda não estava publicado. A base corresponde ao último lote do SABI (14/11/2026). Na base, 448 empresas ativas têm as últimas contas anteriores a 2024. É o que o SABI tem, não falta de atualização.
- **Convidados (todas as entidades adjudicantes, sociedades 5…, `6 - Dados BASE/contar_convidados.py`):**

  | Convidadas em contratos BASE | Total | Já na base | Em falta | Em falta e ativas no SABI |
  | --- | --- | --- | --- | --- |
  | 2026 | 22 628 | 3 290 | 19 338 | 17 333 |
  | 2024-2026 | 42 889 | 4 757 | 38 132 | 33 460 |

  Por frequência (`contar_convites_freq.py`, convites em 2025-2026, em falta e ativas):
  - 3 ou mais convites: 8 927;
  - 5 ou mais: 4 788;
  - 10 ou mais: 1 820.

  Contagens feitas no SABI com `~/sabi-browser/contar-convidados.js` (Portugal + Ativa + lista de NIF, sem exportar).
- **Exportado (escolha do André):** só ativas, convidadas 5 ou mais vezes em 2025-2026, 4 788 empresas, com `~/sabi-browser/exportar-convidados.js` (Portugal + Ativa + lista, três formatos). Ficheiros `PT_Empresas_<Tipo>_20261114_p05.txt`: Empresa 4 788, Administradores 13 368 e Acionistas 10 137 linhas. As três exportações passaram a quota.
- **Supabase:** `sabi.empresas` tem 19 029 empresas, das quais 18 873 estão ativas. A lista de fornecedores do Preventive Report mostra as 18 873 ativas. A cache `incm.cache_dados` foi atualizada pelo `carregar.py`.

## Correr sem gastar o Codespace

O Codespace tem 8 GB de RAM, partilhados por todas as janelas do VS Code, pelas sessões do Claude (cada uma com o seu Playwright MCP) e pelo Chromium do SABI. Regras:

1. **Ler sem clonar.** Para consultar ficheiros de outros repositórios, usar `gh api repos/<dono>/<repo>/contents/<caminho> -H "Accept: application/vnd.github.raw"` em vez de clonar. Se o `GITHUB_TOKEN` do Codespace não chegar a um repositório privado, usar `GH_TOKEN= GITHUB_TOKEN= gh api …`.
2. **Resultados em `resultados/`.** As respostas finais (contagens, resumos, listas pequenas) ficam em `resultados/AAAA-MM-DD_<tema>/` e vão para o GitHub no fim da tarefa.
3. **Dados de trabalho fora do repositório e apagados no fim.**
   - Os brutos do Portal BASE ficam em `~/trabalho-base/brutos` (`6 - Dados BASE/trabalho.py`; muda-se com `BASE_BRUTOS`). Descarregam-se com `python descarregar_base.py`.
   - As capturas dos testes ficam em `~/sabi-browser/testes/`.
   - No fim: `python "6 - Dados BASE/limpar_trabalho.py" --limpar`. Sem `--limpar`, só lista o que há e o tamanho.
4. **Trabalho pesado no GitHub Actions.** O workflow `.github/workflows/portal-base.yml` corre todas as segundas-feiras ou a pedido (Actions > "Portal BASE (semanal)" > Run workflow). Descarrega o Portal BASE, trata os contratos da INCM e refaz o catálogo CPV e as listas de convidados. Carrega no Supabase se existir o secret `SUPABASE_DB_URL` e grava `6 - Dados BASE/saida` e `preventive-report/cpv.json` no repositório. O secret `SUPABASE_DB_URL` (Session pooler do CCP) foi criado no Actions do `ON` a 01/12/2026. A partir da execução de segunda-feira, 07/12, o carregamento no Supabase deixa de ser saltado.
5. **O que não vai para o GitHub.**
   - Os ficheiros exportados do SABI (`5 - Dados SABI/*.txt`, `pacote/`, `teste/`) são dados licenciados e o repositório é público. Ficam no Codespace e no Supabase. Refazê-los obriga a exportar de novo no SABI, o que gasta quota.
   - Os scripts do browser SABI estão versionados em `5 - Dados SABI/automacao/`, e os testes do portal em `preventive-report/testes/`.
6. **Processos.** Terminar no fim o que a sessão lançou: o servidor local `python3 -m http.server 8766`, os scripts em segundo plano e o Playwright MCP próprio. O browser do SABI (`~/sabi-browser`) é partilhado: só se para depois de perguntar.

### Verificação de 01/12/2026

- `atualizar.js` (só contagem): continua sem alterações publicadas desde 15/11/2026; os lotes de 21/11 e 28/11 ainda não estão publicados. Universo ≥ 5 M€: 13 470 empresas, todas já na base (19 029). Novas 0, alteradas 0: nada a exportar.
- `start-browser.sh` passou a arrancar o Chromium com `--disable-dev-shm-usage --disable-gpu`. O `/dev/shm` do Codespace só tem 64 MB, e era a causa provável de a página de pesquisa do SABI ir abaixo ("Page crashed") a 28/11.
- Portal BASE da semana (workflow de 30/11/2026): mais 11 contratos da INCM (3 878 no total). Os 9 NIF desses contratos já estão na base SABI. Os 36 adjudicatários ou convidados da INCM fora da base são NIF que não existem no SABI (lista `nifs_fora_sabi.txt`). Carregado no Supabase a 01/12 a partir do Codespace, porque o workflow não tem o secret `SUPABASE_DB_URL` e saltou esse passo.

### Lote de 28/11 e convidados de 1 a 4 convites (03/12/2026)

- **Lote de 28/11:** exportada a atualização semanal (32 novas e 1 290 alteradas, `_20261128`). Com ela, 14 empresas deixaram de estar ativas.
- **Convidadas 2 a 4 vezes em 2025-2026:** 9 330 ativas exportadas (`_20261128_p02`).
- **Convidadas uma vez:** 13 168 ativas, exportação **recusada por quota** ("limit is reached"). Não foi dividida. Fica pendente até a quota renovar, ou até a Informa ou o gestor da conta dizerem o valor e o período.
- **Supabase:** 28 387 empresas, das quais 28 221 ativas. Detalhe em `resultados/2026-12-03_sabi-convidados/resumo.md`.
- O browser com `--disable-dev-shm-usage` aguentou as contagens com listas de 15 000 NIF sem ir abaixo.

### Revisão e convidadas uma vez em contratos a partir de 50 000 € (04/12/2026)

- Exportadas 3 106 ativas (`_20261128_p03`); base com 31 493 empresas, 31 327 ativas.
- As recusas do SABI foram sempre em exportações acima de 13 000 empresas, e nunca até 9 330: o limite parece ser por exportação e não acumulado. A confirmar com a Informa.
- `atualizar.js` lê a base conhecida do Supabase; `carregar.py` trata "WO" e ">x" nas percentagens; `contar-corte.js` conta listas com filtro de volume de negócios.
- Detalhe, erros e propostas em `resultados/2026-12-04_sabi-revisao/resumo.md`.
- Corte alargado a contratos a partir de 20 000 € (04/12): mais 4 153 ativas (`_20261128_p04`); base com 35 646 empresas, 35 480 ativas. As convidadas uma vez em contratos abaixo de 20 000 € ficam de fora.
- Workflow "Portal BASE (semanal)": o secret de Actions `SUPABASE_DB_URL` existe desde 01/12/2026 (criado depois da execução de 30/11, que por isso saltou a carga). Execução manual de 04/12 confirmada: descarregou, tratou, carregou no Supabase (3 878 contratos), atualizou a cache e gravou os resultados no repositório, em 11 minutos. A carga semanal passa a ser automática.

### Empresas de consultoria ativas (07/12/2026)

Pesquisa: Portugal, Ativa e CAE Rev. 3 só primário (`contar-cae.js` conta, `exportar-cae.js` exporta; passo `passoCAE` em `lib-sabi.js`).

| CAE | Atividade | Ativas no SABI | Situação |
| --- | --- | ---: | --- |
| 70220 | Outras atividades de consultoria para os negócios e a gestão | 16 469 | Por exportar: acima do tamanho seguro de uma exportação, precisa de corte |
| 69200 | Contabilidade e auditoria; consultoria fiscal | 9 664 | Por exportar: a decidir |
| 62020 | Consultoria em informática | 5 599 | Exportado (`_20261128_p06`) |
| 74900 | Outras atividades de consultoria, científicas, técnicas e similares | 3 545 | Exportado (`_20261128_p06`) |
| 71120 | Engenharia e técnicas afins | 6 215 | Exportado (`_20261128_p07`) |
| 70210 | Relações públicas e comunicação | 513 | Exportado (`_20261128_p07`) |
| 73200 | Estudos de mercado e sondagens | 189 | Exportado (`_20261128_p07`) |

- Duas exportações de 9 144 e 6 917 empresas, ambas aceites. Base no Supabase com 49 756 empresas, 49 590 ativas. Cache atualizada.
- Os ficheiros têm de terminar em `_pNN` para o `carregar.py` os reconhecer.

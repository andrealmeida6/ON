# StockList: histórico diário de ações

Objetivo: guardar o histórico diário (Open, High, Low, Close, Adj Close, Volume) desde 2010 das ações do StockList. Os dados atualizam-se sozinhos e servem para o Power BI (`stk_v2.pbix`) e para um site.

## Estado a 01/12/2026

**Feito:**
- schema `stocklist` criado (migração `stocklist_schema`);
- bucket `stocklist` criado (público, máximo de 50 MB por ficheiro, só Parquet ou JSON);
- script [precos.py](../7%20-%20Dados%20StockList/precos.py) e workflow [stocklist.yml](../.github/workflows/stocklist.yml).

**Falta:**
- criar os secrets `SUPABASE_DB_URL` e `SUPABASE_SECRET_KEY` no Actions do repositório `ON`. Hoje não há nenhum. Por isso, o passo "Carregar no Supabase" do Portal BASE também tem sido saltado;
- correr o teste com 20 ações;
- correr a carga completa.

**Regra:** a base de dados do CCP nunca passa dos 500 MB. O script tem três travões, todos configuráveis por variável de ambiente:

| Travão | Valor | O que faz |
| --- | --- | --- |
| `LIMITE_DB_MB` | 450 | Não grava no Postgres se a base de dados toda ficar acima disto |
| `LIMITE_STOCKLIST_MB` | 50 | Não grava se o schema `stocklist` ficar acima disto |
| `LIMITE_STORAGE_MB` | 900 | Não envia ficheiros que façam o Storage do projeto passar disto (a quota é 1 GB) |

Se a base de dados passar dos 480 MB depois de uma carga, o script esvazia a `precos_recentes` e acaba com erro. Cada execução fica registada em `stocklist.execucoes`, com os MB usados. Para ver o espaço a qualquer altura: `select * from stocklist.espaco()`.

## Onde guardar: Supabase, projeto CCP, plano gratuito

Tudo fica no projeto **CCP** (`liaaiosykesmmfrvausv`, eu-west-1), que já tem o SABI e o Portal BASE. Não é preciso conta nova nem cartão.

| Parte | Onde | Conteúdo | Tamanho previsto |
| --- | --- | --- | --- |
| Base de dados | Postgres, schema `stocklist` | Catálogo, últimos 30 dias de cada ação, registo de cargas | < 60 MB (dos ~380 MB livres) |
| Ficheiros | Storage, bucket `stocklist` | Histórico completo em Parquet | ~250–300 MB por cada organização dos ficheiros (ver abaixo) |

**Porquê ficheiros e não tabelas.** Medição feita a 01/12/2026: a AAPL de 04/01/2010 a 01/12/2026 tem 4 254 dias.

| Formato | Tamanho da AAPL |
| --- | --- |
| CSV | 228 KB |
| CSV comprimido | 74 KB |
| Postgres (com índice) | ~400 KB (estimativa) |

Para as 5 802 ações, isto dá cerca de 1,5 GB em Postgres, que não cabem nos 500 MB, e cerca de 250 a 430 MB em ficheiros, que cabem no 1 GB.

**Limites do plano gratuito** (supabase.com/pricing, consultado a 01/12/2026):
- 500 MB de base de dados por projeto;
- 1 GB de ficheiros, 5 GB de egress e 5 GB de egress em cache por mês, contados para toda a organização (os dois projetos somados);
- máximo de 50 MB por ficheiro;
- 2 projetos ativos;
- o projeto pausa ao fim de 1 semana sem atividade, o que a atualização diária evita.

**Uso a 01/12/2026:**
- CCP: 120 MB de base de dados.
- "andrealmeida6's Project": 234 MB de base de dados.
- Storage: 0 nos dois.

**Alternativas analisadas e não escolhidas:**
- **Cloudflare R2:** 10 GB grátis e sem custo de egress. Obriga a uma conta nova e pode pedir método de pagamento. Fica como plano B se o 1 GB não chegar.
- **Turso:** só 10 milhões de linhas escritas por mês, o que não chega para a carga inicial (~15 milhões).
- **Neon:** 0,5 GB por projeto, o mesmo problema que o Supabase.
- **Supabase Pro:** 25 USD por mês.

## Estrutura

### Postgres, schema `stocklist`

Os dados de mercado são públicos, por isso as tabelas ficam com leitura pela API pública só em modo de leitura. É diferente do `sabi` e do `base`, que estão fechados.

| Tabela | Conteúdo |
| --- | --- |
| `stocklist.simbolos` | Ticker Yahoo, nome, tipo (ação, ETF, cripto), moeda, setor, grupo de indústria, indústria, bolsa, mercado, país, escalão de capitalização, ISIN, ativo/delisted |
| `stocklist.precos_recentes` | Últimos 30 dias úteis de cada símbolo (OHLCV), para listagens e filtros rápidos no site |
| `stocklist.cargas` | Por símbolo: última data carregada, fonte, estado (OK, NOT FOUND, erro) e data da carga. Substitui as colunas Source/Status do Power BI |

### Storage, bucket `stocklist` (leitura pública)

| Caminho | Para quê | Atualização |
| --- | --- | --- |
| `acoes/<TICKER>.parquet` | Site: um pedido traz o histórico completo de uma ação | Diária |
| `anos/<AAAA>.parquet` | Power BI e análise: todas as ações de um ano | Os anos fechados quase nunca mudam; o ano corrente muda todos os dias |

No Power BI, a consulta dos anos fechados fica com "Incluir na atualização do relatório" desligado. Cada atualização descarrega só o ano corrente (~20 MB), em vez de todo o histórico (~300 MB). Assim o egress mensal fica bem abaixo dos 5 GB.

## Atualização

- O script em Python (pasta `7 - Dados StockList/`) substitui as consultas M do `stk_v2.pbix`.
- Corre no GitHub Actions nos dias úteis, às 22:30 UTC, depois do fecho de Nova Iorque, e também a pedido. Como o repositório `ON` é público, os minutos são ilimitados.
- **Fonte:** Yahoo, endpoint `v8/finance/chart`, com o User-Agent exatamente `Mozilla/5.0`. Testado a 01/12/2026: o User-Agent completo do Chrome, o do curl, um nome próprio ou nenhum dão 429 logo à primeira.
- **Cada carga refaz o histórico completo de cada ação** (um pedido de ~0,2 s por ação). Assim:
  - não é preciso ler nada do Storage, o que poupa egress;
  - desdobramentos de ações e dividendos (Adj Close) ficam sempre certos.
- **Ritmo:** 3 pedidos por segundo com 4 threads (`YAHOO_RPS`, `WORKERS`).
- **Proteções:**
  - em 429, 5xx ou falha de rede, repete até 6 vezes com espera crescente;
  - com 100 erros 429 seguidos, para;
  - com mais de 5 % de erros, não refaz `anos/` nem `precos_recentes` e ficam os da última execução boa;
  - as ações que falharem nesse dia entram nos ficheiros anuais com o ficheiro do dia anterior.
- **Formatos**, medidos a 01/12/2026 com as 20 maiores ações:

  | Ficheiros | Para quê | Colunas | Formato | Tamanho |
  | --- | --- | --- | --- | --- |
  | `acoes/` | site | com `adj_close` | zstd-19 + `byte_stream_split` nos preços | ~19 B/linha; AAPL completa = 80 KB (com gzip simples eram 130 KB). Leitura: DuckDB, pandas e browser com hyparquet + hyparquet-compressors |
  | `anos/` | Power BI | OHLCV, sem `adj_close`, como o `stk_v2.pbix` | gzip-9 simples, o formato mais seguro para o Power BI | ~24 B/linha |

  Se o Power BI ler `byte_stream_split`, os ficheiros anuais podem descer para ~16 B/linha.
- **Projeção:** com ~15 milhões de linhas, o Storage fica em cerca de 650 MB (290 MB em `acoes/` e 360 MB em `anos/`), abaixo do travão de 900 MB e da quota de 1 GB.
- **Envios:** um ficheiro só é enviado quando o conteúdo muda (o MD5 é comparado com o eTag).
- **Teste local de 01/12/2026** (20 ações, a partir do Codespace): 20 em 20 OK, em 11 s. A base de dados passou de 118,8 para 120,5 MB.
- **Stooq abandonado:** a 01/12/2026 responde com uma página de verificação em JavaScript, com código 200, em vez do CSV.
- **Carga inicial:** histórico completo desde 2010.
- **Cargas diárias:** só os últimos dias (`range=5d`), juntos aos ficheiros existentes.
- **Secrets:** `SUPABASE_DB_URL` (já existe) e uma chave para escrever no Storage (a criar).

## Correções em relação ao `stk_v2.pbix`

1. **URLs mortos.** O FinanceDatabase passou `equities.csv` e `etfs.csv` para pastas com um CSV por bolsa a 02/06/2026. Os dois URLs dão 404.
2. **`fnRetry` devolvia sempre `null`.** O `List.Generate` descarta o passo em que `success = true`. Resultado: todos os símbolos ficavam "NOT FOUND".
3. **ETFs e criptos perdidos.** O `All_Symbols` juntava colunas `Symbol` com `symbol` (maiúsculas e minúsculas diferentes). Os ETFs e as criptos ficavam com `Symbol = null` e desapareciam no `Table.Distinct`.
4. **Código que nunca corria.** `_chk`, `_val` e `waited` não eram usados, por isso a avaliação preguiçosa do M nunca os executava: não havia tratamento de 429/404 nem espera entre tentativas.
5. **Tickers fora da tabela de sufixos.** Ficavam com `.us` (por exemplo `xxx.ns.us`). `BTC-USD` e `BTC-EUR` davam o mesmo ticker.
6. **Escala.** Um pedido por símbolo de todas as bolsas do mundo não termina dentro do limite de 2 horas do Power BI Service.

## Acesso

- **Site:**
  - catálogo e preços recentes: `https://liaaiosykesmmfrvausv.supabase.co/rest/v1/...` com a chave pública (só leitura);
  - histórico: `https://liaaiosykesmmfrvausv.supabase.co/storage/v1/object/public/stocklist/acoes/<TICKER>.parquet`, ficheiro estático servido pela CDN.
- **Power BI:** `Parquet.Document(Web.Contents(".../anos/2026.parquet"))`, ou a ligação Postgres ao schema `stocklist`.

## Riscos

- O Yahoo pode limitar os IPs do GitHub Actions. A primeira execução é um teste com 20 símbolos.
- Os dados do Yahoo são para uso pessoal. Com o bucket público, quem tiver o link consegue descarregá-los.
- O egress (5 GB por mês) e o Storage (1 GB) são partilhados com o resto da organização.
- O universo cabe até ~13 000 símbolos com histórico completo. Não cabe "todas as bolsas do mundo".

## Universo: `AllSTK.xlsx` atualizado a 01/12/2026

O universo é o `AllSTK.xlsx` do repositório `andrealmeida6/StockList`, atualizado no commit `d0af3e2`.

- **Fonte:** stockanalysis.com/stocks, todas as ações cotadas nas bolsas dos EUA. É a mesma fonte da versão de agosto de 2023 (mesmas colunas e mesma classificação de indústrias). A lista tem 12 páginas de 500, e o `robots.txt` permite `/stocks/`.
- **Critério de ativo:** o símbolo tem de estar no diretório oficial do Nasdaq Trader do próprio dia (`nasdaqlisted.txt` e `otherlisted.txt`) e não pode ser *test issue*. A 01/12/2026 ficaram de fora 4 símbolos: BHAI, HZO, KCAC e VAL.
- **Resultado:** 5 570 ações ativas. Face a 2023, mantêm-se 4 024, saíram 1 778 e entraram 1 546.
- **Folhas e colunas:**
  - folha `Sheet2`: Symbol, Company Name, Industry, Market Cap, Exchange;
  - folhas `Alterações vs 2023` e `Sobre`.
- **Formato:**
  - a Market Cap passou a número, formatado como B/M;
  - os tickers estão como texto e no formato Yahoo (`BRK-B`).
- **Erro corrigido:** em 2023, o ticker `TRUE` (TrueCar) estava gravado como booleano.
- **Bolsas:** NASDAQ 3 418, NYSE ~1 900, NYSE American 240, TXSE (Texas Stock Exchange, código "F" no Nasdaq Trader) 10, e outras.
- **Escrita no repositório:** o token do Codespace não escreve no `StockList`, por isso usa-se o token do `gh` guardado: `GH_TOKEN= GITHUB_TOKEN= gh api ...`.

Opcional, por decidir: juntar Lisboa, os ETFs principais e as criptos principais.

## Próximos passos

1. Criar o schema `stocklist` e o bucket.
2. Escrever o script e testar com 20 símbolos.
3. Criar o workflow e fazer a carga inicial.
4. Medir o tamanho real e o egress.
5. Mudar as consultas do `stk_v2.pbix` para a nova fonte.

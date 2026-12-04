# Preventive Report: guia de passagem

Portal de análise preventiva da contratação da INCM (Imprensa Nacional-Casa da Moeda). Cruza os contratos públicos da INCM (Portal BASE) com os dados das empresas (SABI) para avaliar cada pedido de contratação com 11 rotinas de controlo.

- Portal: https://andrealmeida6.github.io/ON/preventive-report/
- Dados: Supabase, projeto **CCP** (`https://liaaiosykesmmfrvausv.supabase.co`)
- Regras de trabalho do projeto: [CLAUDE.md](CLAUDE.md)
- Histórico detalhado: [base-contratos-incm.md](../2%20-%20Ficheiros%20MD/base-contratos-incm.md) e [sabi-extracao-dados.md](../2%20-%20Ficheiros%20MD/sabi-extracao-dados.md)

## Como trabalhar a partir do Supabase

Tudo o que o portal mostra vem do Supabase. Para consultar ou analisar dados, basta o acesso ao projeto CCP (SQL Editor, ou Power BI e Python com a ligação PostgreSQL).

Regras:
- As tabelas têm RLS ativo e não são acessíveis pela chave pública. A página só usa as funções `public.incm_*`, que exigem uma sessão válida.
- Os dados do SABI são licenciados (BvD/Informa). Não podem ser publicados nem copiados para fora do âmbito do projeto.
- Depois de alterar dados de `base` ou `sabi` à mão, correr `select incm.dados_atualizar();`. Sem isso, o portal continua a mostrar os dados anteriores.

## Esquemas e tabelas

### `base`: Portal BASE (dados públicos, dados.gov.pt)

Contratos da INCM (NIF 500792887) de 2012 a 2026.

| Tabela | Linhas | Conteúdo |
| --- | --- | --- |
| `contratos` | 3 878 | Um por contrato: procedimento, fundamentação, CPV, preço base e contratual, adjudicatário, convidados, concorrentes |
| `anuncios` | 803 | Anúncios de procedimentos |
| `modificacoes` | 218 | Modificações contratuais |
| `participacoes` | 7 742 | Uma linha por entidade e contrato, com o papel: Adjudicatário, Convidado ou Concorrente |
| `fornecedores` | 1 272 | Cada entidade que participou com a INCM, com indicadores na INCM e em todos os contratos BASE |
| `fornecedores_entidades` | 68 941 | Para cada fornecedor, as entidades públicas com quem contratou (n.º de contratos e valor) |

### `sabi`: empresas (dados licenciados)

| Tabela | Linhas | Conteúdo |
| --- | --- | --- |
| `empresas` | 35 646 | Uma por NIF: denominação, morada, CAE, estado (`Activa`, etc.), constituição, capital, data das últimas contas, proprietário final |
| `empresas_financeiro` | ~105 000 | Volume de negócios e empregados por ano (até 3 anos) |
| `administradores` | ~129 000 | Gerência e administração (nome, cargo, datas, atual ou anterior) |
| `acionistas` | ~78 000 | Sócios e acionistas, com percentagem direta e total |
| `empresas_historico` | ~37 000 | Versões anteriores de cada empresa, uma por lote |
| `lotes` | | Ficheiros SABI já carregados |

Chave comum: `nif` (9 dígitos). Liga `base.participacoes.nif` e `base.fornecedores.nif` a `sabi.empresas.nif`.

Que empresas estão no `sabi` (não é o universo todo do SABI):
1. Empresas portuguesas ativas com volume de negócios a partir de 5 M€.
2. Todos os adjudicatários, convidados e concorrentes da INCM, de qualquer dimensão e estado.
3. Convidados em contratos públicos de 2025-2026 (qualquer entidade adjudicante), só ativos: com 2 ou mais convites, ou com 1 convite num contrato a partir de 20 000 €.

### `incm`: portal

| Tabela | Conteúdo |
| --- | --- |
| `acessos` | Nomes de entrada autorizados no portal |
| `sessoes` | Sessões abertas (12 horas) |
| `estado` | Pedidos de análise e comentários criados no portal |
| `cache_dados` | Dados já calculados que o portal lê (contratos e fornecedores) |

## Funções

| Função | Para quê |
| --- | --- |
| `public.incm_entrar(nome)`, `public.incm_sessao(token)` | Entrada no portal e validação da sessão |
| `public.incm_dados(token)` | Contratos e fornecedores para o portal (lê `incm.cache_dados`) |
| `public.incm_estado_ler/gravar(token, ...)` | Pedidos e comentários |
| `public.incm_empresas_lista(token)` | Empresas ativas para a lista de fornecedores do formulário |
| `public.incm_empresa_procurar(token, q)`, `public.incm_empresa_ficha(token, nif)` | Pesquisa e ficha de uma empresa |
| `incm.dados_atualizar()` | Recalcula a cache do portal. Só com a ligação de administração |

Para dar acesso ao portal a uma pessoa, acrescentar o nome de entrada em `incm.acessos` (ativo). O nome de entrada funciona como palavra-passe: não o escrever em documentos públicos.

## Como os dados se atualizam

| Fonte | Como | Quando |
| --- | --- | --- |
| Portal BASE | Workflow do GitHub Actions `.github/workflows/portal-base.yml`: descarrega do dados.gov.pt, trata, carrega em `base` e recalcula a cache | Automático, à segunda-feira às 05:00 UTC; também a pedido, em Actions > "Portal BASE (semanal)" |
| SABI | Exportação supervisionada no SABI e carga com `5 - Dados SABI/supabase/carregar.py` (ver `5 - Dados SABI/automacao/`) | Manual, quando o SABI publica um lote novo (normalmente à quinta-feira). Precisa de uma conta SABI própria |

Limites do SABI: no máximo 15 151 empresas por exportação. Exportações acima de cerca de 13 000 empresas foram recusadas ("limit is reached"). Não dividir exportações recusadas sem confirmar com a Informa.

## O que está pendente

- Os convidados uma só vez em contratos abaixo de 20 000 € ficaram de fora do `sabi`, por decisão.
- Os adjudicatários de todos os contratos públicos (cerca de 41 000 em falta) só se trazem com um corte que caiba numa exportação, ou com uma entrega de dados contratada à Informa.
- A lista de unidades orgânicas do portal (U1 a U8) é provisória, à espera da lista real da INCM. Os limiares do CCP usados pelas rotinas ("DL 177/2026") estão por confirmar.
- O portal está no GitHub Pages. A passagem para Power Pages (mockup final e código em `1 - Código VSC/`) ainda não foi feita.
- A entrada no portal é só por nome. Para produção, convém passar a palavras-passe ou a autenticação da organização.

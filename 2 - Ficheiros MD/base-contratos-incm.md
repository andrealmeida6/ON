# Portal BASE: contratos públicos da INCM (2012-2026)

Última atualização: 26/11/2026

Segue o método do `Guia_Extracao_Portal_BASE_INCM_2026.docx`, alargado a todos os anos, para alimentar o protótipo "INCM · Análise Preventiva da Contratação".

## Fonte

dados.gov.pt, conjuntos do IMPIC (licença de domínio público), descarregados a 26/11/2026 para `6 - Dados BASE/brutos/` (fora do git):
- Contratos 2012-2026 (`contratosAAAA.zip`, JSON);
- Anúncios 2012-2026 (`anunciosAAAA.xlsx`);
- Modificações contratuais 2012-2026 (`modcontraAAAA.xlsx`);
- Entidades (`entidades.xlsx`).

## Tratamento

Dados brutos fora do repositório (`~/trabalho-base/brutos`, `python descarregar_base.py`; ver "Correr sem gastar o Codespace" em `sabi-extracao-dados.md`). Workflow semanal: `.github/workflows/portal-base.yml`.

`6 - Dados BASE/processar_base.py [NIF]` (por omissão 500792887, INCM):
- filtra contratos e anúncios pelo NIF da adjudicante; modificações por `idcontrato`;
- separa NIF e nome de adjudicante, adjudicatários, concorrentes e convidados; contagens; datas e valores numéricos; diferença % preço base vs contratual; marca critérios materiais e urgência (art. 24.º, n.º 1, al. c));
- calcula, para cada fornecedor da INCM, indicadores em **todos** os contratos BASE 2012-2026 (todas as entidades): n.º e valor de contratos, entidades adjudicantes, critérios materiais, urgência, ajustes diretos (usados pela rotina 2 do protótipo).

## Resultado (`6 - Dados BASE/saida/`)

| Indicador | Valor |
| --- | --- |
| Contratos INCM 2012-2026 | 3.867 |
| Valor contratual total | 336.497.251,94 € |
| Anúncios | 800 |
| Modificações contratuais | 210 |
| Participações (adjudicatário, concorrente, convidado) | 7.716 |
| Fornecedores distintos | 1.272 |

Ficheiros: `basegov_500792887_2012_2026.xlsx` (Contratos, Anúncios, Modificações, Participações, Fornecedores, Resumo, Dicionário) e os mesmos dados em CSV (`;`, UTF-8).

Comparação com o guia (INCM 2026): anúncios 42 (igual); contratos 173 (o guia tinha 158 à data da sua extração); modificações 5 (guia: 4).

## Ligação ao SABI

- Dos 1.272 fornecedores, 1.250 são sociedades (NIF 5…); 452 já estavam na base SABI; 798 foram pedidos ao SABI por lista de NIF e 761 existem lá.
- Exportados como `PT_Empresas_<Tipo>_20261114_p03.txt` (761 empresas, 2.169 cargos, 1.483 acionistas) e carregados no Supabase.
- 22 fornecedores com NIF 9… (outras entidades) e 37 sociedades não encontradas no SABI ficam só com dados BASE.

- Cobertura final (sem filtro de volume de negócios): 1.233 dos 1.272 fornecedores com NIF estão no SABI (adjudicatários 871/915, concorrentes 620/627, convidados 234/236), incluindo 10 entidades NIF 9… exportadas em `_p04`. 39 NIF não existem no SABI. Há ainda 410 participações só com nome (361 adjudicatários, 41 concorrentes, 8 convidados), sobretudo pessoas singulares e empresas estrangeiras.

## Supabase

`6 - Dados BASE/carregar_supabase.py [NIF]` carrega os CSV no esquema `base` (projeto CCP): `contratos` 3.867, `anuncios` 800, `modificacoes` 210, `participacoes` 7.716, `fornecedores` 1.272. Carga completa por entidade (substitui), RLS ativo, sem acesso público. Liga a `sabi.empresas` por NIF (1.233 fornecedores com dados SABI).

## Protótipo com layout ON

`3 - Mockups/portal-analise-preventiva-incm.html`: cópia do protótipo com o aspeto do portal ESG do ON (`global.css` por caminho relativo + bloco "Pele ON"), mesmas funcionalidades e dados fictícios. Ainda não é secção do `mockup-final.html` nem tem código Power Pages correspondente.

Publicado no GitHub Pages: https://andrealmeida6.github.io/ON/preventive-report/ (`preventive-report/index.html`, gerado por `preventive-report/construir_pagina.py`; título "Preventive Report"; `/ON/incm/` redireciona). Entrada só com nome de utilizador, confirmado pela função `public.incm_acesso_entrar` no Supabase CCP (tabela `incm.acessos`; a lista de nomes fica só no Supabase). Não é segurança forte: a página e os dados fictícios ficam visíveis no código. Listas de seleção e filtros múltiplos com pesquisa; números com espaço como separador de milhares e alinhados à direita nas tabelas; datas dd/mm/aaaa.

### Dados reais (commit 6dc5db3, 27/11/2026)

- Entrada: `public.incm_entrar(nome)` cria uma sessão em `incm.sessoes` (token aleatório, 12 horas) para nomes ativos em `incm.acessos` (a lista fica só no Supabase). `public.incm_sessao(token)` revalida ao voltar à página.
- Dados: `public.incm_dados(token)` devolve contratos BASE (3.867, com procedimento, fundamentação, tipo e alterações convertidos para os códigos do portal) e fornecedores BASE + SABI (constituição, CAE, empregados e faturação de 3 anos, sócios com %, gerência, indicadores BASE nacionais). Sem sessão válida responde "sessão inválida".
- Pedidos e comentários: `public.incm_estado_ler/gravar(token, ...)` em `incm.estado`.
- Tabelas `sabi`, `base` e `incm` com RLS e sem acesso direto pela chave pública; a página não contém dados.
- Página gerada por `preventive-report/construir_pagina.py` a partir do mockup: anos calculados a partir dos contratos (2012-2026), entidades só com nome ou sem NIF com ficha mínima, texto sem separadores " · ".
- Limitações: unidade orgânica não existe no BASE ("Não indicada"), por isso a rotina de fracionamento por unidade e a análise por unidade não têm dados; a rotina 11 usa as modificações da própria INCM; o nome de utilizador funciona como palavra-passe.

Próximo passo possível: substituir os dados fictícios do protótipo (`CT_RAW`, `SUP`) por estes dados reais.

### Cabeçalho e rodapé KPMG On (commit 6ed23ca, 27/11/2026)

- Origem: `Mockup-KPMGOn-Home-Atual.html` (tokens e header de kon-global.css) e `Mockup-Companies-Atual (para partilhar).html` (painel de notificações nv2, menu do avatar, rodapé KPMG). Peças guardadas em `preventive-report/kon-pecas.json`; aplicadas por `preventive-report/layout_kon.py` dentro de `construir_pagina.py`.
- Cabeçalho: logótipo KPMG + "Preventive Report", navegação em pílulas (Pedidos, Análises, Fornecedores, Rotinas; secção ativa com a classe `on`), pílula com meteorologia de Lisboa (IPMA; se não responder em 4 s, Open-Meteo) e hora, idioma, sino com os comentários recentes dos pedidos, menu do avatar com nome, utilizador e "Sair".
- Rodapé KPMG: Legal, Privacy, Contact us e os avisos de copyright das entidades KPMG.
- Mantidos: fundo, funcionalidades, vista mobile (navegação numa linha própria por baixo do cabeçalho).

### Sem dados de demonstração (commit cefb099, 27/11/2026)

- Ficha do fornecedor: "Principais entidades adjudicantes" passa a usar dados reais (`base.fornecedores_entidades`, 68.854 pares fornecedor-entidade, todos os contratos BASE 2012-2026; script `6 - Dados BASE/entidades_por_fornecedor.py`), em vez da repartição simulada com nomes genéricos.
- Retirados do código: pedidos, comentários, contratos, fornecedores e acordos-quadro fictícios do protótipo; o chat mostra só o utilizador da sessão e a Equipa KPMG.
- Separador "Fornecedores" retirado do cabeçalho (a lista continua acessível pelas ligações internas e pelo separador das Análises).
- Ainda não vem do Supabase: lista de unidades orgânicas (U1-U8, do protótipo), limiares e datas do CCP em `CFG`/`FUND` (incluindo o "DL 177/2026" assumido pelo protótipo), dicionários de descrição de CPV e CAE, textos de metodologia das rotinas.

### SABI: fornecedores nacionais (contagens, sem exportação)

| Universo (sociedades, contratos BASE) | No SABI | Ativas | Ativas e não extraídas |
| --- | --- | --- | --- |
| Adjudicatários + convidados + concorrentes 2024-2026 (64.826) | 59.588 | 56.515 | 50.525 |
| Só adjudicatários 2024-2026 (50.384) | 45.951 | 44.614 | 39.527 |
| Só adjudicatários 2026 (30.303) | 27.397 | 27.095 | 23.202 |

Nenhum cabe numa exportação por formato (15.151) nem na quota observada; não exportado.

### Home do KPMG On e página da empresa (commit e4c21bc, 27/11/2026)

- Depois da entrada abre a Home do KPMG On (`#/inicio`, `preventive-report/home_kon.py`, CSS da secção 4 de kon-global.css do `Mockup-KPMGOn-Home-Atual.html`): destaque com a marca KPMG On e saudação, indicadores dos pedidos (aguardam aprovação, submetidos, devolvidos, em preparação), acesso rápido às empresas (só a INCM, com o logótipo branco oficial de incm.pt), acesso rápido ao Preventive Report e "Depende de mim" (pedidos a aguardar aprovação ou devolvidos).
- `#/empresa/incm`: ficha da INCM (NIF, contratos e valor do Portal BASE, pedidos) e serviços; o serviço Preventive Report entra na aplicação (`#/pedidos`).
- Cabeçalho: marca "KPMG On" leva à Home; navegação Início, Pedidos, Análises, Rotinas. Em desktop, faixa de teste e cabeçalho fixos; na Home o cabeçalho fica transparente sobre o destaque e passa a sólido com o scroll, como no KPMG On.
- Correção: o CSS do KPMG On passou a ser recortado nos limites exatos das secções (tokens, header, Home); antes trazia regras soltas de ecrã estreito.

### Ajustes de 27/11/2026 (commits 380c912 e 2766023)

- Entidades relacionadas: só entre entidades adjudicatárias ou convidadas pela INCM (1.018 com NIF, mais as só com nome); concorrentes que nunca foram nenhuma das duas ficam fora das listas. A coluna mostra o número e abre a lista com a ligação (sócio ou gerente comum) e os objetos dos procedimentos em que cada entidade foi fornecedora ou convidada. Excluídos os marcadores do SABI que não são sócios ("There is no shareholders information…", "SELF OWNED", "PUBLIC").
- Métricas só com a INCM: deixam de entrar os contratos nacionais (BaseGov geral); a ficha mostra os procedimentos com a INCM.
- Formulário: unidade orgânica com várias escolhas; pesquisa de fornecedor em toda a base SABI (`incm_empresa_procurar`, sem acentos) e uso de um NIF que não esteja na base (`incm_empresa_ficha` carrega os dados); rodapé com "Guardar rascunho" à esquerda e navegação e "Submeter" à direita; número de pedido corrigido (começa em 001; o pedido existente "PAP-2026/-Infinity" foi criado antes da correção).
- Interface: pesquisa em todas as listas, listas abertas por cima de tudo, janelas com cruz no canto superior direito e fecho com Escape, espaço nos milhares em todos os números, sem travessões, valores em falta como "-".
- Relatório PDF: logótipo da INCM em cada página e download direto (html2canvas + jsPDF, carregados de um CDN só quando se descarrega).
- Rotinas: gráfico por baixo da tabela num painel próprio, sem a coluna repetida de limiares.
- Aplicação instalável: `manifest.webmanifest`, ícones e `sw.js` (página em cache para abrir sem rede; dados do Supabase nunca em cache).

### CPV e listas (27/11/2026)

- CPV no formulário: catálogo completo com 7 671 códigos e descrição em português, retirado de todos os contratos do Portal BASE 2012-2026 (`6 - Dados BASE/catalogo_cpv.py` → `preventive-report/cpv.json`, dados públicos, carregado depois da entrada). A lista abre ao clicar e mostra até 80 resultados. A pesquisa faz-se por código ou descrição, sem acentos e com várias palavras. Aparecem primeiro os resultados em que a frase coincide e os CPV já usados pela INCM, que ficam marcados.
- Listas revistas, todas com pesquisa e abertas por cima do resto da página:
  - formulário: unidade orgânica (várias escolhas), tipo de procedimento, tipo de contrato, fundamentação, CPV e fornecedores;
  - filtros das Análises: anos, procedimento, unidade, CPV, fornecedores e rotinas;
  - chat: "Enviar como".
- As listas abertas fecham ao mudar de ecrã.

### Fornecedores no formulário: só ativas e última prestação de contas (27/11/2026)

- `public.incm_empresas_lista` e `public.incm_empresa_procurar` devolvem só entidades com estado "Activa" no SABI: 14 085 das 14 241 da base. Ficam de fora 156 em dissolução, insolvência, fusão, temporariamente inativas, liquidação ou encerradas. Ficam também de fora 39 entidades só do Portal BASE, cujo estado não se conhece.
- Cada entidade da lista mostra a "Última prestação de contas". É a data de fecho do último exercício com contas no SABI (`sabi.empresas.ultimo_ano_contas`). `incm_empresa_ficha` também passa a devolver o estado e esta data.
- Continua a ser possível escrever um NIF que não esteja na lista ("Usar o NIF…") para convidar uma entidade nova.

### Resultado, barra das rotinas e rede de relações (27/11/2026)

Aplicado por `preventive-report/rede_kon.py` dentro de `construir_pagina.py`.

- **Lista de pedidos, coluna Resultado:** uma barra com um segmento por rotina (11), colorido pelo resultado, e por baixo a contagem "N prioritário(s)" (laranja) e "N a analisar" (amarelo), ou "Sem alertas". Ao passar o cursor, mostra o resultado de cada rotina.
- **Barra das rotinas no resultado do pedido:** fica fixa logo abaixo do cabeçalho, que também é fixo. A posição é calculada pela altura real do cabeçalho em desktop e mobile.
- **Análises, Rotina 6 (rede de entidades relacionadas):** grafo de forças em D3 v7, carregado do CDN só quando é preciso; sem rede, mostra a vista anterior.
  - Um grupo de cada vez, com a lista dos 59 grupos ao lado e o botão "Todos os grupos" para a visão geral.
  - Empresas em círculo, com o tamanho a refletir o valor adjudicado pela INCM: azul escuro para adjudicatárias, azul claro para as que só foram convidadas.
  - Pessoas em comum a laranja; entidades sócias em comum como quadrado roxo.
  - Ligação de sócio a cheio, mais grossa quanto maior a percentagem; gerência ou administração a tracejado.
  - Ao passar o cursor, destaca as ligações dessa entidade e esbate as restantes. Permite arrastar nós, usar zoom (roda do rato e botões) e "Ajustar". Um clique numa empresa abre a ficha.
  - Pesquisa por entidade, NIF ou pessoa: filtra os grupos e marca o nó.
  - Por baixo do grafo, tabela das pessoas ou entidades em comum, com o tipo de ligação a cada empresa.
  - Referências: práticas de grafos de propriedade (Open Ownership, yFiles Company Ownership) e exemplos D3 de destaque da vizinhança, zoom e arrastar.

### Correção: "Não foi possível carregar os dados" (27/11/2026)

- **Causa:** `public.incm_dados` montava todos os dados a cada entrada (3 867 contratos e 1 018 fornecedores com sócios, gerência e faturação), o que demorava perto do limite de 3 s que o Supabase aplica ao papel `anon`. Quando passava o limite, o Supabase cancelava o pedido (erro 500, "statement timeout").
- **Correção:**
  - Os dados ficam calculados em `incm.cache_dados`, através de `incm.dados_atualizar()` (limite de 120 s, sem acesso pela API pública). `incm_dados` passa a ler a cache e responde em cerca de 0,5 s.
  - `6 - Dados BASE/carregar_supabase.py` e `5 - Dados SABI/supabase/carregar.py` atualizam a cache no fim de cada carga. Depois de outra alteração manual aos dados, correr `select incm.dados_atualizar();`.
  - A página repete automaticamente até 2 vezes um pedido ao Supabase que falhe por rede ou erro temporário. Uma sessão inválida não é repetida.

### Instruções do projeto (04/12/2026)

- `preventive-report/CLAUDE.md`: instruções do "Projeto Preventive Report", com as mesmas regras do `CLAUDE.md` da raiz (mockups primeiro e Power Pages em paralelo, estrutura de pastas, mapeamento mockup para snippets e templates, metadados `.yml`). O Claude Code carrega-as quando se trabalha nesta pasta. Os caminhos são relativos à raiz do repositório.

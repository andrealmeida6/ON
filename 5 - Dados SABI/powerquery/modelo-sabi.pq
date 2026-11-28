// =====================================================================
// Modelo Power Query para os CSV exportados do SABI Informa
// ---------------------------------------------------------------------
// Convenção de nomes dos ficheiros (todos na mesma pasta):
//   PT_Empresas_<Tipo>_<AAAAMMDD>[_pNN].txt
//   <Tipo>      = Empresa | Administradores | Acionistas
//   <AAAAMMDD>  = data do lote SABI (sábado a que as alterações se referem)
//   _pNN        = parte, quando um lote tem mais de um ficheiro
// Formato: UTF-16 LE, separador |, campos entre aspas (exportação "Texto" do SABI).
//
// Lógica de continuidade:
//   - Cada ficheiro novo que entra na pasta é lido automaticamente.
//   - Empresas: fica a linha do lote mais recente de cada NIF (tabela Empresas);
//     todas as versões ficam em Empresas_Historico.
//   - Administradores e Acionistas: para cada NIF fica o conjunto do lote mais recente
//     em que a empresa aparece (substitui o conjunto anterior por inteiro).
//   - Lotes: data do último lote carregado (marca d'água) e contagens por ficheiro;
//     a próxima extração semanal é "Relatórios atualizados desde <último lote + 1 dia>".
//
// Como usar no Power BI Desktop:
//   1. Criar o parâmetro PastaSABI (texto) com o caminho da pasta.
//   2. Criar uma consulta em branco por cada bloco abaixo (nome = comentário "Consulta:")
//      e colar o código no Editor Avançado.
//   3. Para SharePoint, trocar a consulta Ficheiros pela variante comentada.
// =====================================================================


// ---------------------------------------------------------------------
// Consulta: PastaSABI   (parâmetro)
// ---------------------------------------------------------------------
"C:\Dados\SABI" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]


// ---------------------------------------------------------------------
// Consulta: fnLerSABI   (função: lê um CSV exportado do SABI)
// ---------------------------------------------------------------------
(conteudo as binary) as table =>
let
    Csv       = Csv.Document(conteudo, [Delimiter = "|", Encoding = 1200, QuoteStyle = QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Csv, [PromoteAllScalars = true]),
    // "Mark" é a coluna de marcação do SABI; "Nome_1" é o nome da empresa repetido
    Limpa     = Table.RemoveColumns(Cabecalho, {"Mark", "Nome_1"}, MissingField.Ignore)
in
    Limpa


// ---------------------------------------------------------------------
// Consulta: Ficheiros
// ---------------------------------------------------------------------
let
    Origem   = Folder.Files(PastaSABI),
    // Variante SharePoint:
    // Origem = Table.SelectRows(SharePoint.Files("https://<tenant>.sharepoint.com/sites/<site>", [ApiVersion = 15]),
    //              each Text.Contains([Folder Path], "/PT Empresas/")),
    SoSABI   = Table.SelectRows(Origem, each Text.StartsWith([Name], "PT_Empresas_") and Text.EndsWith(Text.Lower([Name]), ".txt")),
    Partes   = Table.AddColumn(SoSABI, "Partes", each Text.Split(Text.BeforeDelimiter([Name], ".", {0, RelativePosition.FromEnd}), "_")),
    Tipo     = Table.AddColumn(Partes, "Tipo", each [Partes]{2}, type text),
    DataLote = Table.AddColumn(Tipo, "DataLote", each try Date.FromText([Partes]{3}, [Format = "yyyyMMdd"]) otherwise null, type date),
    Validos  = Table.SelectRows(DataLote, each [DataLote] <> null and List.Contains({"Empresa", "Administradores", "Acionistas"}, [Tipo])),
    Final    = Table.SelectColumns(Validos, {"Name", "Tipo", "DataLote", "Content", "Date modified"})
in
    Final


// ---------------------------------------------------------------------
// Consulta: fnCombinar   (função: junta todos os ficheiros de um tipo)
// ---------------------------------------------------------------------
(tipo as text) as table =>
let
    DoTipo    = Table.SelectRows(Ficheiros, each [Tipo] = tipo),
    Lidos     = Table.AddColumn(DoTipo, "Dados", each fnLerSABI([Content])),
    Colunas   = if Table.IsEmpty(Lidos) then {} else List.Distinct(List.Combine(List.Transform(Lidos[Dados], Table.ColumnNames))),
    Expandido = Table.ExpandTableColumn(Table.SelectColumns(Lidos, {"Name", "DataLote", "Dados"}), "Dados", Colunas),
    NIF       = Table.RenameColumns(Expandido, {{"N.º de contribuinte", "NIF"}, {"Name", "Ficheiro"}}, MissingField.Ignore),
    ComNIF    = Table.SelectRows(NIF, each [NIF] <> null and [NIF] <> "")
in
    ComNIF


// ---------------------------------------------------------------------
// Consulta: Empresas_Historico   (todas as versões de todas as empresas)
// ---------------------------------------------------------------------
let
    Base     = fnCombinar("Empresa"),
    Nomes    = Table.RenameColumns(Base, {
                 {"Nome", "Denominacao"}, {"Código postal", "CodigoPostal"}, {"Forma jurídica", "FormaJuridica"},
                 {"Capital social EUR", "CapitalSocial"}, {"Data de constituição", "DataConstituicao"},
                 {"Situação Actual", "Estado"}, {"Estado detalhado", "EstadoDetalhado"},
                 {"Último Ano Disponível", "UltimoAnoDisponivel"},
                 {"Código da CAE Rev.4 Principal", "CAE"}, {"Descrição da CAE Rev.4 Principal", "CAE_Descricao"},
                 {"Código(s) da CAE Rev.4 Secundária(s)", "CAE_Secundarias"},
                 {"Descrição da(s) CAE Rev.4 Secundária(s)", "CAE_Secundarias_Descricao"},
                 {"Descrição da Actividade", "ObjetoSocial"},
                 {"Proprietário final global - Nome", "PFG_Nome"}, {"Proprietário final global - Nº identificação BvD", "PFG_ID"},
                 {"Proprietário final global - Tipo", "PFG_Tipo"}, {"Proprietário final global - País código ISO", "PFG_Pais"},
                 {"Proprietário final global - Percentagem total", "PFG_PctTotal"},
                 {"Proprietário final doméstico - Nome", "PFD_Nome"}, {"Proprietário final doméstico - Nº identificação BvD", "PFD_ID"}
               }, MissingField.Ignore),
    Tipos    = Table.TransformColumnTypes(Nomes, {
                 {"CapitalSocial", type number}, {"DataConstituicao", type date}, {"UltimoAnoDisponivel", type date}
               }, "pt-PT"),
    AnoBase  = Table.AddColumn(Tipos, "AnoUltimasContas", each try Date.Year([UltimoAnoDisponivel]) otherwise null, Int64.Type)
in
    AnoBase


// ---------------------------------------------------------------------
// Consulta: Empresas   (versão mais recente de cada NIF)
// ---------------------------------------------------------------------
let
    Ordenado = Table.Buffer(Table.Sort(Empresas_Historico, {{"DataLote", Order.Descending}})),
    Recente  = Table.Distinct(Ordenado, {"NIF"}),
    SemAnos  = Table.RemoveColumns(Recente, List.Select(Table.ColumnNames(Recente),
                 each Text.StartsWith(_, "Volume de Negócios") or Text.StartsWith(_, "Número de empregados")))
in
    SemAnos


// ---------------------------------------------------------------------
// Consulta: Empresas_Financeiro   (NIF x Ano: volume de negócios e empregados)
// ---------------------------------------------------------------------
let
    Ordenado  = Table.Buffer(Table.Sort(Empresas_Historico, {{"DataLote", Order.Descending}})),
    Recente   = Table.Distinct(Ordenado, {"NIF"}),
    Colunas   = List.Select(Table.ColumnNames(Recente),
                  each Text.StartsWith(_, "Volume de Negócios") or Text.StartsWith(_, "Número de empregados")),
    Pivot     = Table.UnpivotOtherColumns(Table.SelectColumns(Recente, {"NIF", "AnoUltimasContas"} & Colunas),
                  {"NIF", "AnoUltimasContas"}, "Coluna", "Valor"),
    Indicador = Table.AddColumn(Pivot, "Indicador", each if Text.StartsWith([Coluna], "Volume") then "VolumeNegocios" else "Empregados", type text),
    Desvio    = Table.AddColumn(Indicador, "Desvio", each
                  if Text.Contains([Coluna], "Ano - 2") then 2 else if Text.Contains([Coluna], "Ano - 1") then 1 else 0, Int64.Type),
    Ano       = Table.AddColumn(Desvio, "Ano", each [AnoUltimasContas] - [Desvio], Int64.Type),
    Numero    = Table.TransformColumns(Ano, {{"Valor", each try Number.FromText(_, "pt-PT") otherwise null, type number}}),
    Tabela    = Table.Pivot(Table.SelectColumns(Numero, {"NIF", "Ano", "Indicador", "Valor"}), {"VolumeNegocios", "Empregados"}, "Indicador", "Valor"),
    SemVazios = Table.SelectRows(Tabela, each [Ano] <> null)
in
    SemVazios


// ---------------------------------------------------------------------
// Consulta: fnUltimoConjunto   (função: por NIF, fica só o lote mais recente)
// ---------------------------------------------------------------------
(t as table) as table =>
let
    Ultimo = Table.Group(t, {"NIF"}, {{"DataLoteMax", each List.Max([DataLote]), type date}}),
    Junta  = Table.NestedJoin(t, {"NIF", "DataLote"}, Ultimo, {"NIF", "DataLoteMax"}, "U", JoinKind.Inner),
    Final  = Table.RemoveColumns(Junta, {"U"})
in
    Final


// ---------------------------------------------------------------------
// Consulta: Administradores
// ---------------------------------------------------------------------
let
    Base   = fnUltimoConjunto(fnCombinar("Administradores")),
    Nomes  = Table.RenameColumns(Base, {
               {"Nome", "Denominacao"}, {"Nome completo", "Pessoa"}, {"UCI (Identificador de contacto)", "PessoaID"},
               {"Título de trabalho", "Cargo"}, {"Data de nomeação", "DataNomeacao"}, {"Data de demissão", "DataSaida"},
               {"Actual ou anterior", "Situacao"}
             }, MissingField.Ignore),
    Tipos  = Table.TransformColumnTypes(Nomes, {{"DataNomeacao", type date}, {"DataSaida", type date}}, "pt-PT"),
    Pessoa = Table.SelectRows(Tipos, each [Pessoa] <> null and [Pessoa] <> "")
in
    Pessoa


// ---------------------------------------------------------------------
// Consulta: Acionistas
// ---------------------------------------------------------------------
let
    Base   = fnUltimoConjunto(fnCombinar("Acionistas")),
    Nomes  = Table.RenameColumns(Base, {
               {"Nome", "Denominacao"}, {"Accionista - Nome", "Acionista"}, {"Accionista - Nº identificação BvD", "AcionistaID"},
               {"Accionista - Tipo", "AcionistaTipo"}, {"Accionista - País código ISO", "AcionistaPais"},
               {"Accionista - Percentagem directa", "PctDireta"}, {"Accionista - Percentagem total", "PctTotal"},
               {"Accionista - Fonte informação", "Fonte"}, {"Accionista - Data informação", "DataInformacao"},
               {"Shareholder - Also a manager", "TambemGestor"}
             }, MissingField.Ignore),
    Pct    = Table.TransformColumns(Nomes, {
               {"PctDireta", each try Number.FromText(_, "pt-PT") / 100 otherwise null, Percentage.Type},
               {"PctTotal",  each try Number.FromText(_, "pt-PT") / 100 otherwise null, Percentage.Type}}),
    // ID BvD "PT" + 9 dígitos = empresa portuguesa: devolve o NIF do acionista (útil para SGPS)
    NIFAc  = Table.AddColumn(Pct, "AcionistaNIF", each
               let id = [AcionistaID] in
               if id <> null and Text.Length(id) = 11 and Text.StartsWith(id, "PT") and Value.Is(Value.FromText(Text.Middle(id, 2)), type number)
               then Text.Middle(id, 2) else null, type text),
    ComNome = Table.SelectRows(NIFAc, each [Acionista] <> null and [Acionista] <> "")
in
    ComNome


// ---------------------------------------------------------------------
// Consulta: Lotes   (controlo: o que já foi carregado e qual é a marca d'água)
// ---------------------------------------------------------------------
let
    Contagens = Table.AddColumn(Ficheiros, "Linhas", each Table.RowCount(fnLerSABI([Content])), Int64.Type),
    Tabela    = Table.SelectColumns(Contagens, {"Name", "Tipo", "DataLote", "Linhas", "Date modified"}),
    Ordenada  = Table.Sort(Tabela, {{"DataLote", Order.Descending}, {"Tipo", Order.Ascending}}),
    // Data a usar na próxima extração semanal: "Relatórios atualizados" desde este dia
    ComProx   = Table.AddColumn(Ordenada, "ProximaExtracaoDesde", each Date.AddDays(List.Max(Ordenada[DataLote]), 1), type date)
in
    ComProx

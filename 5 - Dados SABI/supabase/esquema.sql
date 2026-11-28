-- Esquema Supabase (PostgreSQL) para os dados SABI Informa.
-- RLS ativo em todas as tabelas e sem políticas: só a ligação de serviço (postgres / service_role)
-- lê e escreve. Não expor estas tabelas pela API pública (chave anon).

create schema if not exists sabi;

create table if not exists sabi.lotes (
  ficheiro      text primary key,
  tipo          text not null check (tipo in ('Empresa', 'Administradores', 'Acionistas')),
  data_lote     date not null,
  linhas        integer not null,
  carregado_em  timestamptz not null default now()
);

create table if not exists sabi.empresas (
  nif                        text primary key,
  bvd_id                     text,
  denominacao                text,
  morada                     text,
  codigo_postal              text,
  localidade                 text,
  concelho                   text,
  distrito                   text,
  forma_juridica             text,
  capital_social             numeric,
  data_constituicao          date,
  estado                     text,
  ultimo_ano_contas          date,
  cae                        text,
  cae_descricao              text,
  cae_secundarias            text,
  cae_secundarias_descricao  text,
  objeto_social              text,
  pfg_nome                   text,
  pfg_id                     text,
  pfg_tipo                   text,
  pfg_pais                   text,
  pfg_pct_total              numeric,
  pfd_nome                   text,
  pfd_id                     text,
  data_lote                  date not null,
  ficheiro                   text not null references sabi.lotes (ficheiro),
  atualizado_em              timestamptz not null default now()
);

-- Todas as versões recebidas (uma linha por empresa e por ficheiro)
create table if not exists sabi.empresas_historico (
  like sabi.empresas including defaults,
  primary key (nif, ficheiro)
);

create table if not exists sabi.empresas_financeiro (
  nif              text not null references sabi.empresas (nif) on delete cascade,
  ano              integer not null,
  volume_negocios  numeric,
  empregados       numeric,
  data_lote        date not null,
  primary key (nif, ano)
);

create table if not exists sabi.administradores (
  id             bigint generated always as identity primary key,
  nif            text not null,
  pessoa         text,
  pessoa_id      text,
  cargo          text,
  data_nomeacao  date,
  data_saida     date,
  situacao       text,
  data_lote      date not null,
  ficheiro       text not null references sabi.lotes (ficheiro)
);
create index if not exists administradores_nif on sabi.administradores (nif);
create index if not exists administradores_pessoa on sabi.administradores (pessoa_id);
create index if not exists administradores_ficheiro on sabi.administradores (ficheiro);

create table if not exists sabi.acionistas (
  id               bigint generated always as identity primary key,
  nif              text not null,
  acionista        text,
  acionista_id     text,
  acionista_nif    text,
  acionista_tipo   text,
  acionista_pais   text,
  pct_direta       numeric,
  pct_total        numeric,
  fonte            text,
  data_informacao  text,
  tambem_gestor    text,
  data_lote        date not null,
  ficheiro         text not null references sabi.lotes (ficheiro)
);
create index if not exists acionistas_nif on sabi.acionistas (nif);
create index if not exists acionistas_acionista_nif on sabi.acionistas (acionista_nif);
create index if not exists acionistas_ficheiro on sabi.acionistas (ficheiro);
create index if not exists empresas_ficheiro on sabi.empresas (ficheiro);

alter table sabi.lotes               enable row level security;
alter table sabi.empresas            enable row level security;
alter table sabi.empresas_historico  enable row level security;
alter table sabi.empresas_financeiro enable row level security;
alter table sabi.administradores     enable row level security;
alter table sabi.acionistas          enable row level security;

revoke all on schema sabi from anon, authenticated;
revoke all on all tables in schema sabi from anon, authenticated;

-- Controlo de carregamento
alter table sabi.lotes add column if not exists concluido boolean not null default false;

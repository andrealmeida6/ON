"""Carrega os CSV do Portal BASE (saida/base_<NIF>_*.csv) para o Supabase, esquema `base`.

Uso: python carregar_supabase.py [NIF=500792887]   (precisa de SUPABASE_DB_URL)
Os dados são públicos (dados.gov.pt); cada execução substitui o conteúdo das tabelas da entidade
(carga completa, idempotente). RLS ativo e sem acesso pela API pública, como no esquema `sabi`.
"""
import csv, os, re, sys
import psycopg

NIF = sys.argv[1] if len(sys.argv) > 1 else "500792887"
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "saida")
TABELAS = ["contratos", "anuncios", "modificacoes", "participacoes", "fornecedores", "fornecedores_entidades"]

DATA = re.compile(r"^data|Data|^DataLimite", re.I)
NUM = re.compile(r"preco|Preco|valor|Valor|^Dif_|^N_|NumPropostas|^BASE_|^INCM_|prazoExecucao|^Ano$|modifPrazoExecucao", re.I)


def tipo(col):
    if NUM.search(col) and not col.lower().startswith("data"):
        return "numeric"
    if DATA.search(col):
        return "date"
    return "text"


def nome_sql(col):
    c = re.sub(r"[^a-z0-9_]", "_", col.lower().replace("º", "").replace("ç", "c").replace("ã", "a").replace("é", "e"))
    return re.sub(r"_+", "_", c).strip("_")


def valor(v, t):
    v = (v or "").strip()
    if v in ("", "None", "nan"):
        return None
    if t == "numeric":
        try:
            return float(v)
        except ValueError:
            return None
    if t == "date":
        return v[:10] if re.match(r"\d{4}-\d{2}-\d{2}", v) else None
    return v


url = os.environ.get("SUPABASE_DB_URL") or sys.exit("Falta SUPABASE_DB_URL")
with psycopg.connect(url) as con, con.cursor() as cur:
    cur.execute("create schema if not exists base")
    for t in TABELAS:
        f = os.path.join(SAIDA, f"base_{NIF}_{t}.csv")
        if not os.path.exists(f):
            print(f"sem ficheiro: {f}"); continue
        linhas = list(csv.DictReader(open(f, encoding="utf-8-sig"), delimiter=";"))
        cols = list(linhas[0].keys()) if linhas else []
        tipos = {c: tipo(c) for c in cols}
        sqlcols = [nome_sql(c) for c in cols]
        defs = ", ".join(f"{s} {tipos[c]}" for c, s in zip(cols, sqlcols))
        cur.execute(f"create table if not exists base.{t} (entidade_nif text not null, {defs}, carregado_em timestamptz not null default now())")
        for c, s in zip(cols, sqlcols):     # colunas novas em futuras versões dos ficheiros
            cur.execute(f"alter table base.{t} add column if not exists {s} {tipos[c]}")
        cur.execute(f"delete from base.{t} where entidade_nif = %s", (NIF,))
        with cur.copy(f"copy base.{t} (entidade_nif, {', '.join(sqlcols)}) from stdin") as cp:
            for l in linhas:
                cp.write_row([NIF] + [valor(l[c], tipos[c]) for c in cols])
        cur.execute(f"alter table base.{t} enable row level security")
        cur.execute(f"revoke all on table base.{t} from anon, authenticated")
        print(f"base.{t}: {len(linhas)} linhas")
    cur.execute("create index if not exists contratos_id on base.contratos (idcontrato)")
    cur.execute("create index if not exists participacoes_nif on base.participacoes (nif)")
    cur.execute("create index if not exists fornecedores_nif on base.fornecedores (nif)")
    cur.execute("revoke all on schema base from anon, authenticated")
    con.commit()
    cur.execute("select incm.dados_atualizar()")   # cache dos dados do Preventive Report
    con.commit()
    print("cache incm.cache_dados atualizada")

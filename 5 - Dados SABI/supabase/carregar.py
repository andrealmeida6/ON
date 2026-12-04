"""Carrega os CSV SABI (PT_Empresas_<Tipo>_<AAAAMMDD>[_pNN].txt) para o Supabase, de forma incremental.

Uso:
  python carregar.py <pasta dos CSV> --simular        # lê e valida, não liga à base
  python carregar.py <pasta dos CSV>                  # carrega (precisa de SUPABASE_DB_URL)

SUPABASE_DB_URL: ligação PostgreSQL do projeto (Settings > Database > Connection string, "Session pooler"),
guardada como Codespaces secret ou variável de ambiente; nunca no código.

Lógica:
  - cada ficheiro é carregado uma só vez (tabela sabi.lotes), por ordem de data do lote;
  - Empresa: guarda a versão em empresas_historico; atualiza empresas e empresas_financeiro
    se o lote for igual ou mais recente que o que lá está;
  - Administradores / Acionistas: para cada NIF do ficheiro, substitui o conjunto anterior
    (de lotes iguais ou mais antigos) pelo do ficheiro.
"""
import csv, io, os, re, sys
from datetime import date, datetime

PADRAO = re.compile(r"^PT_Empresas_(Empresa|Administradores|Acionistas)_(\d{8})(?:_p(\d+))?\.txt$")
VAZIO = {"", "n.d.", "n.a.", "-", "n.s."}


def txt(v):
    v = (v or "").strip()
    return None if v in VAZIO else v


def num(v):
    v = txt(v)
    if v is None:
        return None
    if v in ("WO",):            # "wholly owned" nas percentagens do SABI
        return 100.0
    v = v.lstrip("><= ")        # ">50,0" fica 50.0 (limite inferior)
    try:
        return float(v.replace(".", "").replace(",", ".")) if "," in v else float(v)
    except ValueError:
        return None


def data(v):
    v = txt(v)
    if v is None:
        return None
    for f in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(v, f).date()
        except ValueError:
            pass
    return None


def ler(caminho):
    texto = open(caminho, "rb").read().decode("utf-16")
    if "not allowed" in texto[:300]:
        raise ValueError(f"{caminho}: ficheiro de recusa do SABI, não é um export válido")
    linhas = list(csv.reader(io.StringIO(texto), delimiter="|"))
    cab, dados = linhas[0], [l for l in linhas[1:] if any(c.strip() for c in l)]
    # coluna "Nome" aparece duas vezes no formato Empresa: a segunda chama-se Nome_1
    vistos, nomes = {}, []
    for c in cab:
        n = vistos.get(c, 0); vistos[c] = n + 1
        nomes.append(c if n == 0 else f"{c}_{n}")
    return [dict(zip(nomes, l)) for l in dados]


def ficheiros(pasta):
    lista = []
    for f in os.listdir(pasta):
        m = PADRAO.match(f)
        if m:
            tipo, d, parte = m.groups()
            lista.append((datetime.strptime(d, "%Y%m%d").date(), int(parte or 1), tipo, f))
    ordem = {"Empresa": 0, "Administradores": 1, "Acionistas": 2}
    return sorted(lista, key=lambda x: (x[0], x[1], ordem[x[2]]))


def linha_empresa(r, lote, ficheiro):
    return {
        "nif": txt(r.get("N.º de contribuinte")), "bvd_id": txt(r.get("BvD ID")),
        "denominacao": txt(r.get("Nome")), "morada": txt(r.get("Morada")),
        "codigo_postal": txt(r.get("Código postal")), "localidade": txt(r.get("Localidade")),
        "concelho": txt(r.get("Concelho")), "distrito": txt(r.get("Distrito")),
        "forma_juridica": txt(r.get("Forma jurídica")), "capital_social": num(r.get("Capital social EUR")),
        "data_constituicao": data(r.get("Data de constituição")), "estado": txt(r.get("Situação Actual")),
        "ultimo_ano_contas": data(r.get("Último Ano Disponível")),
        "cae": txt(r.get("Código da CAE Rev.4 Principal")), "cae_descricao": txt(r.get("Descrição da CAE Rev.4 Principal")),
        "cae_secundarias": txt(r.get("Código(s) da CAE Rev.4 Secundária(s)")),
        "cae_secundarias_descricao": txt(r.get("Descrição da(s) CAE Rev.4 Secundária(s)")),
        "objeto_social": txt(r.get("Descrição da Actividade")),
        "pfg_nome": txt(r.get("Proprietário final global - Nome")), "pfg_id": txt(r.get("Proprietário final global - Nº identificação BvD")),
        "pfg_tipo": txt(r.get("Proprietário final global - Tipo")), "pfg_pais": txt(r.get("Proprietário final global - País código ISO")),
        "pfg_pct_total": num(r.get("Proprietário final global - Percentagem total")),
        "pfd_nome": txt(r.get("Proprietário final doméstico - Nome")), "pfd_id": txt(r.get("Proprietário final doméstico - Nº identificação BvD")),
        "data_lote": lote, "ficheiro": ficheiro,
    }


def linhas_financeiro(r, lote):
    nif, ult = txt(r.get("N.º de contribuinte")), data(r.get("Último Ano Disponível"))
    if not nif or not ult:
        return []
    out = []
    for desvio, suf in ((0, "Último ano dísp."), (1, "Ano - 1"), (2, "Ano - 2")):
        vn, emp = num(r.get(f"Volume de Negócios EUR {suf}")), num(r.get(f"Número de empregados {suf}"))
        if vn is not None or emp is not None:
            out.append({"nif": nif, "ano": ult.year - desvio, "volume_negocios": vn, "empregados": emp, "data_lote": lote})
    return out


def linha_admin(r, lote, ficheiro):
    return {"nif": txt(r.get("N.º de contribuinte")), "pessoa": txt(r.get("Nome completo")),
            "pessoa_id": txt(r.get("UCI (Identificador de contacto)")), "cargo": txt(r.get("Título de trabalho")),
            "data_nomeacao": data(r.get("Data de nomeação")), "data_saida": data(r.get("Data de demissão")),
            "situacao": txt(r.get("Actual ou anterior")), "data_lote": lote, "ficheiro": ficheiro}


def linha_acionista(r, lote, ficheiro):
    aid = txt(r.get("Accionista - Nº identificação BvD"))
    anif = aid[2:] if aid and re.fullmatch(r"PT\d{9}", aid) else None
    return {"nif": txt(r.get("N.º de contribuinte")), "acionista": txt(r.get("Accionista - Nome")),
            "acionista_id": aid, "acionista_nif": anif, "acionista_tipo": txt(r.get("Accionista - Tipo")),
            "acionista_pais": txt(r.get("Accionista - País código ISO")),
            "pct_direta": num(r.get("Accionista - Percentagem directa")), "pct_total": num(r.get("Accionista - Percentagem total")),
            "fonte": txt(r.get("Accionista - Fonte informação")), "data_informacao": txt(r.get("Accionista - Data informação")),
            "tambem_gestor": txt(r.get("Shareholder - Also a manager")), "data_lote": lote, "ficheiro": ficheiro}


def preparar(pasta, lote, tipo, f):
    rows = ler(os.path.join(pasta, f))
    if tipo == "Empresa":
        emp = [linha_empresa(r, lote, f) for r in rows]
        emp = [e for e in emp if e["nif"]]
        fin = [x for r in rows for x in linhas_financeiro(r, lote)]
        return {"empresas": emp, "financeiro": fin, "linhas": len(rows)}
    if tipo == "Administradores":
        return {"admin": [a for a in (linha_admin(r, lote, f) for r in rows) if a["nif"] and a["pessoa"]], "linhas": len(rows)}
    return {"acion": [a for a in (linha_acionista(r, lote, f) for r in rows) if a["nif"] and a["acionista"]], "linhas": len(rows)}


def inserir(cur, tabela, linhas):
    if not linhas:
        return
    cols = list(linhas[0].keys())
    with cur.copy(f"copy {tabela} ({', '.join(cols)}) from stdin") as cp:
        for l in linhas:
            cp.write_row([l[c] for c in cols])


def carregar(pasta):
    import psycopg
    url = os.environ.get("SUPABASE_DB_URL")
    if not url:
        sys.exit("Falta SUPABASE_DB_URL (Codespaces secret ou variável de ambiente).")
    with psycopg.connect(url, autocommit=False) as con:
        with con.cursor() as cur:
            cur.execute(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "esquema.sql"), encoding="utf-8").read())
            con.commit()
            cur.execute("select ficheiro from sabi.lotes")
            feitos = {r[0] for r in cur.fetchall()}
        for lote, parte, tipo, f in ficheiros(pasta):
            if f in feitos:
                print(f"já carregado: {f}")
                continue
            p = preparar(pasta, lote, tipo, f)
            with con.cursor() as cur:
                cur.execute("insert into sabi.lotes (ficheiro, tipo, data_lote, linhas) values (%s, %s, %s, %s)", (f, tipo, lote, p["linhas"]))
                if tipo == "Empresa":
                    cur.execute("create temp table t_emp (like sabi.empresas including defaults) on commit drop")
                    inserir(cur, "t_emp", p["empresas"])
                    cur.execute("insert into sabi.empresas_historico select * from t_emp on conflict do nothing")
                    cols = [c for c in p["empresas"][0].keys()] if p["empresas"] else []
                    sets = ", ".join(f"{c} = excluded.{c}" for c in cols if c != "nif") + ", atualizado_em = now()"
                    cur.execute(f"insert into sabi.empresas ({', '.join(cols)}) select {', '.join(cols)} from t_emp "
                                f"on conflict (nif) do update set {sets} where sabi.empresas.data_lote <= excluded.data_lote")
                    cur.execute("create temp table t_fin (like sabi.empresas_financeiro) on commit drop")
                    inserir(cur, "t_fin", p["financeiro"])
                    cur.execute("insert into sabi.empresas_financeiro select * from t_fin on conflict (nif, ano) do update set "
                                "volume_negocios = excluded.volume_negocios, empregados = excluded.empregados, data_lote = excluded.data_lote "
                                "where sabi.empresas_financeiro.data_lote <= excluded.data_lote")
                else:
                    tabela, linhas = ("sabi.administradores", p["admin"]) if tipo == "Administradores" else ("sabi.acionistas", p["acion"])
                    nifs = sorted({l["nif"] for l in linhas})
                    cur.execute(f"delete from {tabela} where nif = any(%s) and data_lote <= %s", (nifs, lote))
                    inserir(cur, tabela, linhas)
                cur.execute("update sabi.lotes set concluido = true where ficheiro = %s", (f,))
            con.commit()
            print(f"carregado: {f} ({p['linhas']} linhas)")
        with con.cursor() as cur:   # cache dos dados do Preventive Report (se o esquema incm existir)
            cur.execute("select to_regprocedure('incm.dados_atualizar()') is not null")
            if cur.fetchone()[0]:
                cur.execute("select incm.dados_atualizar()"); con.commit(); print("cache incm.cache_dados atualizada")


def simular(pasta):
    total = {}
    for lote, parte, tipo, f in ficheiros(pasta):
        p = preparar(pasta, lote, tipo, f)
        resumo = {k: len(v) for k, v in p.items() if isinstance(v, list)}
        print(f"{f}: lote {lote}, {p['linhas']} linhas -> {resumo}")
        for k, v in resumo.items():
            total[k] = total.get(k, 0) + v
    print("total:", total)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    simular(sys.argv[1]) if "--simular" in sys.argv else carregar(sys.argv[1])

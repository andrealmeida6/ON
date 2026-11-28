"""Extração Portal BASE (dados.gov.pt) para uma entidade adjudicante, todos os anos.

Segue o método do "Guia de Extração de Dados do Portal BASE / dados.gov.pt" (INCM, 2026):
filtro pelo NIF da adjudicante, modificações por idcontrato, separação NIF/nome, contagens de
convidados e concorrentes, datas e valores convertidos, diferença % preço base vs contratual.
Nenhum valor é inventado: campos vazios na origem ficam vazios.

Uso: python processar_base.py [NIF=500792887]
Entradas: brutos/contratosAAAA.zip (JSON), brutos/anunciosAAAA.xlsx, brutos/modcontraAAAA.xlsx, brutos/entidades.xlsx
Saídas (pasta saida/): Excel com folhas Contratos, Anúncios, Modificações, Participações, Fornecedores,
Resumo e Dicionário; os mesmos dados em CSV (UTF-8) para Supabase/Power BI.
"""
import csv, glob, json, os, re, sys, zipfile
from collections import Counter, defaultdict
from datetime import datetime

import ijson
import openpyxl

NIF = sys.argv[1] if len(sys.argv) > 1 else "500792887"
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, "saida")
sys.path.insert(0, AQUI); from trabalho import BRUTOS   # dados brutos fora do repositório
os.makedirs(SAIDA, exist_ok=True)


def limpa(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return v
    v = str(v).replace('\\"', '"').replace("\r", " ").replace("\n", " ")
    v = re.sub(r"\s+", " ", v).strip()
    return v or None


def num(v):
    if v in (None, "", "None", "Inexistente"):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        try:
            return float(str(v).replace(".", "").replace(",", "."))
        except ValueError:
            return None


def data(v):
    v = limpa(v)
    if not v:
        return None
    for f in ("%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(v[:19], f).date().isoformat()
        except ValueError:
            pass
    return v


def entidades(lista):
    """Lista de entidades do JSON (dicts com nifEntContrato/descEntContrato) -> [(nif, nome)]."""
    out = []
    if not lista:
        return out
    if isinstance(lista, str):
        for parte in re.split(r"[;\n]", lista):
            m = re.match(r"\s*(\d{9})\s*[--]\s*(.+)", parte)
            if m:
                out.append((m.group(1), limpa(m.group(2))))
        return out
    for e in lista:
        if isinstance(e, dict):
            nif = limpa(e.get("nifEntContrato") or e.get("NIPCEntidade") or e.get("nif"))
            nome = limpa(e.get("descEntContrato") or e.get("Entidade") or e.get("nome"))
            out.append((None if nif in (None, "-") else nif, nome))
        elif isinstance(e, str):
            # concorrentes: "504615947-1 - MEO - ..." ou "514181435-GROWSKILLS ..."
            m = re.match(r"\s*(\d{9})(?:-\d+)?\s*[--]?\s*(.*)", e)
            out.append((m.group(1), limpa(m.group(2))) if m else (None, limpa(e)))
    return out


def junta(pares, i):
    return "; ".join(p[i] or "" for p in pares) or None


URGENCIA = re.compile(r"urg[êe]ncia|al[íi]nea c\) do n\.?º? ?1 do artigo 24|artigo 24\.?º?,? n\.?º? ?1,? al[íi]nea c\)", re.I)
MATERIAL = re.compile(r"artigo 2[4-7]\.?º", re.I)

contratos, participacoes = [], []
nac = defaultdict(lambda: Counter())          # NIF adjudicatário -> indicadores nacionais
nac_nome = {}
nac_valor = defaultdict(float)
nac_ent = defaultdict(set)

for z in sorted(glob.glob(os.path.join(BRUTOS, "contratos*.zip"))):
    ano_f = re.search(r"(\d{4})", os.path.basename(z)).group(1)
    n_ano = n_incm = 0
    with zipfile.ZipFile(z) as zf:
        nome = [n for n in zf.namelist() if n.lower().endswith(".json")][0]
        with zf.open(nome) as fh:
            for c in ijson.items(fh, "item", use_float=True):
                n_ano += 1
                adjte = entidades(c.get("adjudicante"))
                adjs = entidades(c.get("adjudicatarios"))
                fund = limpa(c.get("fundamentacao")) or ""
                crit_mat = (limpa(c.get("CritMateriais")) or "").lower() == "sim"
                urg = bool(URGENCIA.search(fund))
                ad = "ajuste direto" in (limpa(c.get("tipoprocedimento")) or "").lower()
                preco = num(c.get("precoContratual"))
                for nif_a, nome_a in adjs:
                    if not nif_a:
                        continue
                    k = nac[nif_a]
                    k["n"] += 1; k["mat"] += crit_mat; k["urg"] += urg; k["ad"] += ad
                    k["incm"] += any(a[0] == NIF for a in adjte)
                    nac_valor[nif_a] += preco or 0
                    nac_nome.setdefault(nif_a, nome_a)
                    for a in adjte:
                        nac_ent[nif_a].add(a[0])
                if not any(a[0] == NIF for a in adjte):
                    continue
                n_incm += 1
                conc = entidades(c.get("concorrentes"))
                conv = entidades(c.get("entidadesConvidadas"))
                pb = num(c.get("precoBaseProcedimento"))
                cpv = c.get("CPV") or []
                lotes = c.get("Lotes") or []
                idc = limpa(c.get("idcontrato"))
                contratos.append({
                    "idcontrato": idc, "idprocedimento": limpa(c.get("idprocedimento")), "Ano": c.get("Ano") or int(ano_f),
                    "dataPublicacao": data(c.get("dataPublicacao")), "dataCelebracaoContrato": data(c.get("dataCelebracaoContrato")),
                    "dataDecisaoAdjudicacao": data(c.get("dataDecisaoAdjudicacao")), "dataFechoContrato": data(c.get("dataFechoContrato")),
                    "Adjudicante_NIF": junta(adjte, 0), "Adjudicante_Nome": junta(adjte, 1),
                    "tipoContrato": "; ".join(limpa(t) or "" for t in (c.get("tipoContrato") or [])) or None,
                    "tipoprocedimento": limpa(c.get("tipoprocedimento")), "fundamentacao": fund or None,
                    "fundamentAjusteDireto": limpa(c.get("fundamentAjusteDireto")), "CritMateriais": limpa(c.get("CritMateriais")),
                    "Urgencia": "Sim" if urg else "Não",
                    "objectoContrato": limpa(c.get("objectoContrato")), "descContrato": limpa(c.get("descContrato")),
                    "CPV_Principal": next((limpa(x.get("cpvID")) for x in cpv if (x.get("CPVObjeto") or "") == "Principal"), limpa(cpv[0].get("cpvID")) if cpv else None),
                    "CPV_Descricao": next((limpa(x.get("cpvdescricao")) for x in cpv if (x.get("CPVObjeto") or "") == "Principal"), limpa(cpv[0].get("cpvdescricao")) if cpv else None),
                    "CPVs": "; ".join(f"{limpa(x.get('cpvID'))} - {limpa(x.get('cpvdescricao'))}" for x in cpv) or None,
                    "Adjudicatario_NIF": junta(adjs, 0), "Adjudicatario_Nome": junta(adjs, 1),
                    "Adjudicatario_PME": "; ".join(limpa(e.get("adjudicatarioPME")) or "" for e in (c.get("adjudicatarios") or []) if isinstance(e, dict)) or None,
                    "Convidados_NIF": junta(conv, 0), "Convidados_Nome": junta(conv, 1), "N_Convidados": len(conv),
                    "Concorrentes_NIF": junta(conc, 0), "Concorrentes_Nome": junta(conc, 1), "N_Concorrentes": len(conc),
                    "NumPropostas": sum(int(l.get("NumPropostas") or 0) for l in lotes if isinstance(l, dict)) if lotes else None,
                    "precoBaseProcedimento": pb, "precoContratual": preco, "PrecoTotalEfetivo": num(c.get("PrecoTotalEfetivo")),
                    "precoEstimadoProc": num(c.get("precoEstimadoProc")),
                    "Dif_PrecoBase_Contratual_pct": round((pb - preco) / pb * 100, 2) if pb and preco is not None else None,
                    "prazoExecucao": c.get("prazoExecucao"), "localExecucao": "; ".join(limpa(x) or "" for x in (c.get("localExecucao") or [])) or None,
                    "numAcordoQuadro": limpa(c.get("numAcordoQuadro")), "DescrAcordoQuadro": limpa(c.get("DescrAcordoQuadro")),
                    "ProcedimentoCentralizado": limpa(c.get("ProcedimentoCentralizado")), "compraConjunta": limpa(c.get("compraConjunta")),
                    "criterioAdjudicacao": "; ".join(sorted({limpa(l.get("criterioAdjudicacaoTipo")) or "" for l in lotes if isinstance(l, dict)})) or None,
                    "nAnuncio": limpa(c.get("nAnuncio")), "IDAnuncio": limpa(c.get("IDAnuncio")), "TipoAnuncio": limpa(c.get("TipoAnuncio")),
                    "regime": limpa(c.get("regime")), "estadoContrato": limpa(c.get("estadoContrato")), "tipoFimContrato": limpa(c.get("tipoFimContrato")),
                    "CausasAlteraPrazo": limpa(c.get("CausasAlteraPrazo")), "CausasAlteraPreco": limpa(c.get("CausasAlteraPreco")),
                    "ContratEcologico": limpa(c.get("ContratEcologico")), "ocorrencias": c.get("ocorrencias"),
                    "linkPecasProc": limpa(c.get("linkPecasProc")), "Observacoes": limpa(c.get("Observacoes")),
                })
                for papel, lista in (("Adjudicatário", adjs), ("Concorrente", conc), ("Convidado", conv)):
                    for nif_p, nome_p in lista:
                        participacoes.append({"idcontrato": idc, "Ano": c.get("Ano") or int(ano_f),
                                              "dataCelebracaoContrato": data(c.get("dataCelebracaoContrato")),
                                              "papel": papel, "NIF": nif_p, "Nome": nome_p})
    print(f"{os.path.basename(z)}: {n_ano} contratos, {n_incm} da entidade {NIF}", flush=True)

ids = {c["idcontrato"] for c in contratos}

# Anúncios: filtro pelo NIF da entidade
anuncios = []
for f in sorted(glob.glob(os.path.join(BRUTOS, "anuncios*.xlsx"))):
    ws = openpyxl.load_workbook(f, read_only=True).active
    it = ws.iter_rows(values_only=True); h = [str(x) for x in next(it)]
    i = h.index("nifEntidade"); n = 0
    for r in it:
        if str(r[i]).strip() == NIF:
            d = {k: limpa(v) for k, v in zip(h, r)}
            for k in ("dataPublicacao", "DataLimitePropostas"):
                d[k] = data(d.get(k))
            d["PrecoBase"] = num(d.get("PrecoBase"))
            anuncios.append(d); n += 1
    print(f"{os.path.basename(f)}: {n} anúncios", flush=True)

# Modificações: join por idcontrato com os contratos filtrados
modificacoes = []
for f in sorted(glob.glob(os.path.join(BRUTOS, "modcontra*.xlsx"))):
    ws = openpyxl.load_workbook(f, read_only=True).active
    it = ws.iter_rows(values_only=True); h = [str(x) for x in next(it)]
    i = h.index("idcontrato"); n = 0
    for r in it:
        idm = limpa(r[i])
        idm = str(int(idm)) if isinstance(idm, float) and idm.is_integer() else (str(idm) if idm is not None else None)
        if idm in ids:
            d = {k: limpa(v) for k, v in zip(h, r)}
            d["idcontrato"] = idm
            for k in ("modifContratoData", "modifDataPublicacao"):
                d[k] = data(d.get(k))
            d["modifContratoPrecoAlterado"] = num(d.get("modifContratoPrecoAlterado"))
            modificacoes.append(d); n += 1
    print(f"{os.path.basename(f)}: {n} modificações", flush=True)

# Fornecedores: todos os NIF que participaram em contratos da entidade, com indicadores nacionais BASE
papeis = defaultdict(Counter)
for p in participacoes:
    if p["NIF"]:
        papeis[p["NIF"]][p["papel"]] += 1
        nac_nome.setdefault(p["NIF"], p["Nome"])
val_incm = defaultdict(float)
for c in contratos:
    for nf in (c["Adjudicatario_NIF"] or "").split("; "):
        if nf:
            val_incm[nf] += c["precoContratual"] or 0
fornecedores = []
for nf, pc in sorted(papeis.items(), key=lambda x: -sum(x[1].values())):
    k = nac.get(nf, Counter())
    fornecedores.append({
        "NIF": nf, "Nome": nac_nome.get(nf), "NIF_portugues_empresa": "Sim" if re.fullmatch(r"[5-9]\d{8}", nf or "") else "Não",
        "INCM_Adjudicacoes": pc["Adjudicatário"], "INCM_Valor_Adjudicado": round(val_incm[nf], 2),
        "INCM_Concorrencias": pc["Concorrente"], "INCM_Convites": pc["Convidado"],
        "BASE_Contratos_Total": k["n"], "BASE_Valor_Total": round(nac_valor.get(nf, 0), 2),
        "BASE_Entidades_Adjudicantes": len(nac_ent.get(nf, ())),
        "BASE_CritMateriais": k["mat"], "BASE_Urgencia": k["urg"], "BASE_AjusteDireto": k["ad"],
        "BASE_Pct_Material_ou_Urgencia": round((k["mat"] + k["urg"]) / k["n"] * 100, 1) if k["n"] else None,
    })

# Escrita: CSV + Excel
def csv_out(nome, linhas):
    if not linhas:
        return
    cols = list(dict.fromkeys(k for l in linhas for k in l))
    with open(os.path.join(SAIDA, nome), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";"); w.writeheader(); w.writerows(linhas)

pref = f"base_{NIF}"
csv_out(f"{pref}_contratos.csv", contratos); csv_out(f"{pref}_anuncios.csv", anuncios)
csv_out(f"{pref}_modificacoes.csv", modificacoes); csv_out(f"{pref}_participacoes.csv", participacoes)
csv_out(f"{pref}_fornecedores.csv", fornecedores)

total = sum(c["precoContratual"] or 0 for c in contratos)
resumo = [("Entidade adjudicante (NIF)", NIF),
          ("Designação", contratos[0]["Adjudicante_Nome"] if contratos else None),
          ("Período", f"{min(c['Ano'] for c in contratos)}-{max(c['Ano'] for c in contratos)}" if contratos else None),
          ("Contratos", len(contratos)), ("Valor contratual total (€)", round(total, 2)),
          ("Anúncios", len(anuncios)), ("Modificações contratuais", len(modificacoes)),
          ("Fornecedores (adjudicatários, concorrentes, convidados)", len(fornecedores)),
          ("Fonte", "dados.gov.pt - Portal BASE / IMPIC, ficheiros anuais (licença de domínio público)"),
          ("Data de extração", datetime.now().strftime("%Y-%m-%d %H:%M")), ("", "")]
resumo += [("Contratos por ano", "")] + sorted(Counter(c["Ano"] for c in contratos).items())
resumo += [("", ""), ("Contratos por tipo de procedimento", "")] + Counter(c["tipoprocedimento"] for c in contratos).most_common()
resumo += [("", ""), ("Contratos por tipo de contrato", "")] + Counter(c["tipoContrato"] for c in contratos).most_common()
resumo += [("", ""), ("Top 10 adjudicatários (valor €)", "")] + [(f"{f['Nome']} ({f['NIF']})", f["INCM_Valor_Adjudicado"]) for f in sorted(fornecedores, key=lambda x: -x["INCM_Valor_Adjudicado"])[:10]]

DIC = {
    "Adjudicante_NIF / Adjudicante_Nome": "Entidade adjudicante, separada em NIF e designação",
    "Adjudicatario_NIF / Adjudicatario_Nome": "Adjudicatário(s); vários separados por '; '",
    "Convidados_NIF / Convidados_Nome / N_Convidados": "Entidades convidadas e respetiva contagem (contagem calculada, não original)",
    "Concorrentes_NIF / Concorrentes_Nome / N_Concorrentes": "Concorrentes e respetiva contagem (calculada)",
    "NumPropostas": "Soma do n.º de propostas indicado nos lotes",
    "Urgencia": "Sim quando a fundamentação refere urgência (art. 24.º, n.º 1, al. c) do CCP)",
    "Dif_PrecoBase_Contratual_pct": "(preço base − preço contratual) ÷ preço base × 100, quando ambos existem e o base ≠ 0",
    "precoBaseProcedimento / precoContratual / PrecoTotalEfetivo": "Valores em euros, numéricos, como publicados (sem IVA quando aplicável)",
    "CPV_Principal / CPV_Descricao / CPVs": "Código CPV principal e lista completa de CPV",
    "papel (Participações)": "Adjudicatário, Concorrente ou Convidado num contrato da entidade",
    "BASE_* (Fornecedores)": "Indicadores do fornecedor em todos os contratos BASE 2012-2026, de todas as entidades adjudicantes",
    "BASE_Pct_Material_ou_Urgencia": "(contratos com critérios materiais + com urgência) ÷ contratos totais × 100",
    "INCM_* (Fornecedores)": "Participação do fornecedor nos contratos da entidade filtrada",
}

wb = openpyxl.Workbook(); wb.remove(wb.active)
def folha(nome, linhas):
    ws = wb.create_sheet(nome)
    if not linhas:
        ws.append(["(sem registos)"]); return
    cols = list(dict.fromkeys(k for l in linhas for k in l))
    ws.append(cols)
    for l in linhas:
        ws.append([l.get(k) for k in cols])
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
folha("Contratos", contratos); folha("Anúncios", anuncios); folha("Modificações", modificacoes)
folha("Participações", participacoes); folha("Fornecedores", fornecedores)
ws = wb.create_sheet("Resumo"); [ws.append(list(r)) for r in resumo]
ws = wb.create_sheet("Dicionário"); ws.append(["Coluna", "Explicação"]); [ws.append([k, v]) for k, v in DIC.items()]
xl = os.path.join(SAIDA, f"basegov_{NIF}_2012_2026.xlsx"); wb.save(xl)
print(f"\nContratos {len(contratos)} | Anúncios {len(anuncios)} | Modificações {len(modificacoes)} | "
      f"Participações {len(participacoes)} | Fornecedores {len(fornecedores)} | Valor {total:,.2f} €\n-> {xl}")

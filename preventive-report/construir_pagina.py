"""Gera preventive-report/index.html (GitHub Pages) a partir do mockup 3 - Mockups/portal-analise-preventiva-incm.html.

- texto: separadores " · " passam a " - "; faixa superior simples;
- data de hoje real em vez da data fixa da demonstração;
- utilizador que entrou substitui o utilizador de demonstração;
- entrada com sessão no Supabase (incm_entrar / incm_sessao) e dados reais (incm_dados):
  contratos do Portal BASE e fornecedores BASE + SABI; pedidos e comentários gravados no Supabase
  (incm_estado_ler / incm_estado_gravar). Sem sessão válida as funções não devolvem dados.

Uso: python preventive-report/construir_pagina.py
"""
import os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
MOCKUP = os.path.join(AQUI, "..", "3 - Mockups", "portal-analise-preventiva-incm.html")
SAIDA = os.path.join(AQUI, "index.html")
URL = "https://liaaiosykesmmfrvausv.supabase.co"
CHAVE = "sb_publishable_Z2xBi8qtciQmZyc302DTmQ_r0epf0SV"   # chave pública: sozinha não dá acesso a dados


def limpar_texto(s):
    s = s.replace(" · ", " - ")
    s = re.sub(r'<div class="demo-flag">.*?</div>', '<div class="demo-flag">Ambiente de testes</div>', s, count=1, flags=re.S)
    return s


CABECA = """<script>
/* Utilizador da sessão (definido após a entrada) */
window.USER_NOME = function () { return window.INCM_USER || 'Utilizador'; };
/* Anos com contratos (Portal BASE) */
window.ANOS_CT = function () { var a = {}; CT.forEach(function (c) { var y = (c.data || '').slice(0, 4); if (/^20\\d\\d$/.test(y)) a[y] = 1; }); return Object.keys(a).sort(); };
</script>
"""

BLOCO = r"""
<!-- Entrada e dados (Supabase). As funções só devolvem dados com uma sessão válida. -->
<style>
  .incm-sair{margin-left:10px;border:1px solid var(--line,#E2E8F0);background:#fff;color:var(--primary,#00338D);border-radius:999px;padding:7px 14px;font:600 13px/1 inherit;cursor:pointer}
  .incm-sair:hover{background:var(--secondary-50,#EEF4FF)}
  .ps-acesso .ps-ent-esq h1{color:#fff;font-size:clamp(26px,2.6vw,36px);line-height:1.15;letter-spacing:-.4px;margin:14px 0 0;max-width:520px}
  .ps-acesso .ps-ent-esq .ps-acesso-marca{color:#fff}
  .ps-acesso .ps-ent-dir h2{color:var(--primary,#00338D)}
  .incm-carga{font-size:14px;color:var(--muted,#64748B);margin-top:14px}
</style>
<script>
(function () {
  'use strict';
  var CFG = { url: '__URL__', chave: '__CHAVE__' };
  var CHAVE = 'incm_sessao';
  var ler = function () { try { return JSON.parse(localStorage.getItem(CHAVE)); } catch (e) { return null; } };
  var gravar = function (a) { try { localStorage.setItem(CHAVE, JSON.stringify(a)); } catch (e) {} };
  var esquecer = function () { try { localStorage.removeItem(CHAVE); localStorage.removeItem('incm_acesso'); } catch (e) {} };
  var sessao = null;

  var rpc = function (fn, corpo) {
    return fetch(CFG.url + '/rest/v1/rpc/' + fn, {
      method: 'POST',
      headers: { apikey: CFG.chave, Authorization: 'Bearer ' + CFG.chave, 'Content-Type': 'application/json' },
      body: JSON.stringify(corpo)
    }).then(function (r) {
      return r.text().then(function (t) {
        var v = t ? JSON.parse(t) : null;
        if (!r.ok) { var e = new Error((v && v.message) || ('Supabase ' + r.status)); e.sessao = v && v.code === '28000'; throw e; }
        return v;
      });
    });
  };

  /* ---------- dados reais -> estruturas do portal ---------- */
  var aplicar = function (d, est) {
    var cts = d.contratos || [], fs = d.fornecedores || [];
    CT.length = 0;
    cts.forEach(function (c) {
      var adj = c.adj || ('N:' + (c.adjNome || 'Adjudicatário não indicado')), ok = function (x) { return x && /[0-9A-Za-z]/.test(x); }, conv = (c.conv || []).filter(ok), prop = (c.prop || []).filter(ok);
      if (adj && !conv.length && !prop.length) { conv = [adj]; prop = [adj]; }
      var dt = (c.alt || []).reduce(function (s, a) { return s + (+a[2] || 0); }, 0);
      CT.push({ id: c.id, data: c.data || '1900-01-01', objeto: c.objeto || '', cpv: c.cpv || '', un: 'NA', proc: c.proc, fund: c.fund, tipo: c.tipo,
        pb: c.pb, valor: c.valor, adj: adj, conv: conv, prop: prop, prazo: c.prazo, prazoReal: c.prazo == null ? null : c.prazo + dt,
        alt: c.alt || [], aq: c.aq || null, qty: null, qun: null });
      if (c.fund && !FUND[c.fund]) FUND[c.fund] = { proc: c.proc, art: c.fundTxt || c.fund, txt: c.fundTxt || 'Fundamentação não indicada',
        mat: /^a2[4-7]/.test(c.fund), urg: c.fund === 'a24_1_c', tipos: ['bens', 'serv', 'loc', 'obras'] };
    });
    UNIDADES.NA = 'Não indicada no Portal BASE';

    var temCpv = {}; CPV.forEach(function (x) { temCpv[x[0]] = 1; });
    cts.forEach(function (c) { if (c.cpv && !temCpv[c.cpv]) { CPV.push([c.cpv, c.cpvTxt || '']); temCpv[c.cpv] = 1; } });

    var aqs = {};
    cts.forEach(function (c) {
      if (!c.aq) return;
      var a = aqs[c.aq] || (aqs[c.aq] = { id: c.aq, nome: c.aqTxt || ('Acordo-quadro ' + c.aq), cpv: [], coc: [], ref: null });
      var p = (c.cpv || '').slice(0, 5); if (p && a.cpv.indexOf(p) < 0) a.cpv.push(p);
      if (c.adj && a.coc.indexOf(c.adj) < 0) a.coc.push(c.adj);
    });
    AQS.length = 0; Object.keys(aqs).forEach(function (k) { AQS.push(aqs[k]); });

    /* execução por fornecedor (contratos INCM): alterações e desvios médios */
    var exe = {};
    CT.forEach(function (c) {
      if (!c.adj) return;
      var k = exe[c.adj] || (exe[c.adj] = { n: 0, moc: 0, comp: 0, inc: 0, pro: 0, rev: 0, sp: 0, np: 0, st: 0, nt: 0 });
      k.n++;
      var tipos = {}; c.alt.forEach(function (a) { tipos[a[0]] = 1; });
      if (tipos.MOC) k.moc++; if (tipos.COMP) k.comp++; if (tipos.INC) k.inc++; if (tipos.PRO) k.pro++; if (tipos.REV) k.rev++;
      if (tipos.MOC || tipos.COMP || tipos.INC) {
        var dv = c.alt.filter(function (a) { return a[0] !== 'PRO' && a[0] !== 'REV'; }).reduce(function (s, a) { return s + (+a[1] || 0); }, 0);
        var dtt = c.alt.filter(function (a) { return a[0] !== 'PRO'; }).reduce(function (s, a) { return s + (+a[2] || 0); }, 0);
        if (c.valor) { k.sp += dv / c.valor * 100; k.np++; }
        if (c.prazo) { k.st += dtt / c.prazo * 100; k.nt++; }
      }
    });

    SUP.length = 0;
    fs = fs.filter(function (f) { return f.id && /[0-9A-Za-z]/.test(f.id); });
    CAE_TXT['—'] = '';
    fs.forEach(function (f) {
      var k = exe[f.id] || { n: 0, moc: 0, comp: 0, inc: 0, pro: 0, rev: 0, np: 0, nt: 0 };
      var bg = f.bg || {};
      SUP.push({ id: f.id, nome: f.nome || f.nif, nif: f.nif, criacao: f.criacao || null, cae: (f.cae && f.cae.length) ? f.cae : ['—'], concelho: f.concelho || '',
        objeto: f.objeto || '', emp: f.emp || {}, fat: f.fat || {}, socios: f.socios || [], gestao: f.gestao || [], ents: f.ents || [],
        bg: { n: bg.n || 0, valor: bg.valor || 0, mat: bg.mat || 0, urg: bg.urg || 0,
              k: { n: k.n, moc: k.moc, comp: k.comp, inc: k.inc, pro: k.pro, rev: k.rev,
                   dP: k.np ? Math.round(k.sp / k.np * 10) / 10 : 0, dT: k.nt ? Math.round(k.st / k.nt * 10) / 10 : 0 } } });
      if (f.caeTxt && f.cae && f.cae[0] && !CAE_TXT[f.cae[0]]) CAE_TXT[f.cae[0]] = f.caeTxt;
    });
    /* entidades referidas nos contratos sem ficha (só nome, ou NIF sem dados): ficha mínima */
    var tem = {}; SUP.forEach(function (s) { tem[s.id] = 1; });
    var minima = function (id) {
      if (!id || tem[id]) return; tem[id] = 1;
      var semNif = id.indexOf('N:') === 0;
      SUP.push({ id: id, nome: semNif ? id.slice(2) : id, nif: semNif ? '' : id, criacao: null, cae: ['—'], concelho: '', objeto: '',
        emp: {}, fat: {}, socios: [], gestao: [], bg: { n: 0, valor: 0, mat: 0, urg: 0, k: exe[id] ? { n: exe[id].n, moc: exe[id].moc, comp: exe[id].comp, inc: 0, pro: exe[id].pro, rev: exe[id].rev, dP: 0, dT: 0 } : { n: 0, moc: 0, comp: 0, inc: 0, pro: 0, rev: 0, dP: 0, dT: 0 } } });
    };
    CT.forEach(function (c) { minima(c.adj); c.conv.forEach(minima); c.prop.forEach(minima); });
    Object.keys(SUPM).forEach(function (k) { delete SUPM[k]; });
    SUP.forEach(function (s) { SUPM[s.id] = s; });

    PEDIDOS = (est && Array.isArray(est.pedidos)) ? est.pedidos : [];
    CHAT = (est && est.chat && typeof est.chat === 'object') ? est.chat : {};
    Object.keys(RES).forEach(function (k) { delete RES[k]; });
  };

  /* ---------- gravação no Supabase (pedidos e comentários) ---------- */
  var tempo = {};
  var guardar = function (chave, valor) {
    clearTimeout(tempo[chave]);
    tempo[chave] = setTimeout(function () {
      if (!sessao) return;
      rpc('incm_estado_gravar', { p_token: sessao.token, p_chave: chave, p_valor: valor }).catch(function (e) {
        if (e.sessao) { esquecer(); location.reload(); } else if (typeof toast === 'function') toast('Não foi possível gravar no servidor');
      });
    }, 600);
  };
  persist = function () { guardar('pedidos', PEDIDOS); };
  chatSave = function () { guardar('chat', CHAT); };
  resetDemo = function () { location.reload(); };

  /* ---------- utilizador ---------- */
  var mostrarUtilizador = function () {
    window.INCM_USER = sessao.nome;
    if (typeof SENDERS === 'object' && SENDERS.ana) { SENDERS.ana.name = sessao.nome; SENDERS.ana.role = 'INCM'; Object.keys(SENDERS).forEach(function (k) { if (k !== 'ana' && k !== 'kpmg') delete SENDERS[k]; }); if (typeof CH === 'object' && !SENDERS[CH.as]) CH.as = 'ana'; }
    var u = document.getElementById('uname'); if (u) u.textContent = sessao.nome;
    var ul = document.getElementById('ulogin'); if (ul) ul.textContent = sessao.login;
    var ini = sessao.nome.split(/\s+/).filter(Boolean).map(function (w) { return w[0]; }).slice(0, 2).join('').toUpperCase();
    document.querySelectorAll('.konh-avatar').forEach(function (a) { a.textContent = ini; a.title = sessao.nome; });
    var sair = document.getElementById('konhSair');
    if (sair && !sair.dataset.ligado) { sair.dataset.ligado = '1'; sair.addEventListener('click', function (e) { e.preventDefault(); esquecer(); location.reload(); }); }
    if (window.konhAtualizar) window.konhAtualizar();
  };

  /* ---------- ecrã de entrada ---------- */
  var ecra = null;
  var abrirEcra = function () {
    ecra = document.createElement('div');
    ecra.className = 'ps-acesso';
    ecra.setAttribute('role', 'dialog'); ecra.setAttribute('aria-modal', 'true'); ecra.setAttribute('aria-labelledby', 'ac-tit');
    ecra.innerHTML = '<div class="ps-ent"><div class="ps-ent-esq ps-fundo-marca"><div><b class="ps-acesso-marca">INCM</b>' +
      '<h1>Monitorização preventiva da contratação</h1></div></div>' +
      '<div class="ps-ent-dir"><h2 id="ac-tit">Entrar</h2>' +
      '<form class="ps-login" novalidate><div class="ps-campo"><label class="ps-lab" for="ac-user">Nome de utilizador</label>' +
      '<input id="ac-user" class="ps-in" type="text" autocomplete="username" autocapitalize="none" spellcheck="false" required></div>' +
      '<div class="ps-aviso err" role="alert" hidden></div>' +
      '<button type="submit" class="ps-btn pri">Continuar</button><div class="incm-carga" hidden>A carregar dados</div></form></div></div>';
    document.body.appendChild(ecra);
    document.body.classList.add('ps-acesso-on');
    var form = ecra.querySelector('form'), input = ecra.querySelector('input'), btn = ecra.querySelector('button'), erro = ecra.querySelector('.ps-aviso');
    var aviso = function (t) { erro.textContent = t; erro.hidden = !t; };
    input.focus();
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var nome = input.value.trim();
      if (!nome) { aviso('Introduza o nome de utilizador.'); return; }
      btn.disabled = true; btn.textContent = 'A verificar'; aviso('');
      rpc('incm_entrar', { p_utilizador: nome }).then(function (a) {
        if (!a || !a.token) { btn.disabled = false; btn.textContent = 'Continuar'; aviso('Este utilizador não tem acesso.'); input.select(); return; }
        sessao = a; gravar(a); carregar();
      }).catch(function () {
        btn.disabled = false; btn.textContent = 'Continuar';
        aviso('Não foi possível verificar o utilizador. Verifique a ligação e tente de novo.');
      });
    });
  };
  var fecharEcra = function () { if (ecra) { ecra.remove(); ecra = null; } document.body.classList.remove('ps-acesso-on'); };

  /* ---------- carregamento ---------- */
  var carregar = function () {
    if (!ecra) abrirEcra();
    var c = ecra.querySelector('.incm-carga'), b = ecra.querySelector('button'), f = ecra.querySelector('.ps-campo');
    c.hidden = false; b.hidden = true; f.hidden = true;
    Promise.all([rpc('incm_dados', { p_token: sessao.token }), rpc('incm_estado_ler', { p_token: sessao.token })]).then(function (r) {
      aplicar(r[0], r[1]);
      mostrarUtilizador();
      fecharEcra();
      route();
    }).catch(function (e) {
      if (e.sessao) { esquecer(); sessao = null; c.hidden = true; b.hidden = false; f.hidden = false; b.disabled = false; b.textContent = 'Continuar';
        var er = ecra.querySelector('.ps-aviso'); er.textContent = 'A sessão terminou. Entre de novo.'; er.hidden = false; return; }
      c.textContent = 'Não foi possível carregar os dados. Recarregue a página.';
    });
  };

  var iniciar = function () {
    abrirEcra();
    var guardado = ler();
    if (!guardado || !guardado.token) return;
    rpc('incm_sessao', { p_token: guardado.token }).then(function (a) {
      if (a && a.token) { sessao = a; gravar(a); carregar(); } else esquecer();
    }).catch(function () {});
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar); else iniciar();
})();
</script>
""".replace("__URL__", URL).replace("__CHAVE__", CHAVE)

s = open(MOCKUP, encoding="utf-8").read()
s = limpar_texto(s)
s = s.replace("const TODAY = '2026-11-20';", "const TODAY = new Date().toISOString().slice(0, 10);", 1)
s = s.replace("'Ana Ribeiro'", "USER_NOME()")

def tirar_const(s, nome, vazio):
    """Substitui 'const NOME = <literal>;' por 'const NOME = <vazio>;' (conta parênteses, ignora texto entre aspas)."""
    i = s.find('const ' + nome + ' = ')
    if i < 0: return s
    j = s.find('=', i) + 1
    while s[j] in ' \n': j += 1
    abre = s[j]; fecha = {'[': ']', '{': '}'}[abre]; d = 0; k = j; q = None
    while True:
        ch = s[k]
        if q:
            if ch == '\\': k += 2; continue
            if ch == q: q = None
        elif ch in '\'"`': q = ch
        elif ch == abre: d += 1
        elif ch == fecha:
            d -= 1
            if d == 0: break
        k += 1
    return s[:j] + vazio + s[k+1:]

s = tirar_const(s, 'PEDIDOS_SEED', '[]')
s = tirar_const(s, 'CHAT_SEED', '{}')
old_bg = s[s.find('function bgTop(s){'):s.find('}))', s.find('function bgTop(s){')) + 3]
assert old_bg.startswith('function bgTop') and 'BG_ENT' in old_bg, 'bgTop'
s = s.replace(old_bg, "function bgTop(s){ return (s.ents||[]).map(x=>({ent:x.ent, n:x.n, v:x.v}));")
s = tirar_const(s, 'BG_ENT', '[]')
for _n in ('CT_RAW', 'SUP', 'AQS'):
    s = tirar_const(s, _n, '[]')

for a, b in [
    ('\n  <p class="note noprint">Protótipo com dados fictícios guardados localmente no browser. <a href="javascript:resetDemo()">Repor dados de demonstração</a>.</p>', ''),
    ("anos: ()=>['2024','2025','2026'].map(y=>[y,y])", "anos: ()=>ANOS_CT().map(y=>[y,y])"),
    ("AF.anos.length ? [...AF.anos].sort() : ['2024','2025','2026']", "AF.anos.length ? [...AF.anos].sort() : ANOS_CT()"),
    ("BaseGov geral (3 anos)", "BaseGov (2012-2026)"),
    ("BaseGov (geral, 3 anos)", "BaseGov (2012-2026)"),
    ("(INCM + BaseGov, 3 anos)", "(INCM + BaseGov, 2012-2026)"),
    ("(BaseGov + INCM, 3 anos)", "(BaseGov + INCM, 2012-2026)"),
    ("Contratos da INCM (histórico de 3 anos)", "Contratos da INCM (2012-2026)"),
]:
    assert a in s, a
    s = s.replace(a, b)
# favicon: quadrado azul liso
FAVICON = ('<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,'
           '%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 64 64%27%3E'
           '%3Crect width=%2764%27 height=%2764%27 rx=%2714%27 fill=%27%2300338D%27/%3E%3C/svg%3E">')
s, n = re.subn(r'<link rel="icon"[^>]*>', FAVICON, s)
assert n == 1, n
s = re.sub(r"<title>[^<]*</title>", '<meta name="robots" content="noindex, nofollow">\n<title>Preventive Report</title>', s, count=1)
i = s.find("<script"); s = s[:i] + CABECA + s[i:]
j = s.rfind("</body>"); s = s[:j] + BLOCO + s[j:]
import sys; sys.path.insert(0, AQUI); import layout_kon; s = layout_kon.aplicar(s)
import home_kon; s = home_kon.aplicar(s)
open(SAIDA, "w", encoding="utf-8").write(s)
print("gerado", SAIDA, len(s), "| ' · ' restantes:", s.count(" · "))

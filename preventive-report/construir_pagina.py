"""Gera preventive-report/index.html (GitHub Pages) a partir do mockup 3 - Mockups/portal-analise-preventiva-incm.html.

- texto: separadores " · " passam a " - "; faixa superior simples;
- data de hoje real em vez da data fixa da demonstração;
- utilizador que entrou substitui o utilizador de demonstração;
- entrada com sessão no Supabase (incm_entrar / incm_sessao) e dados reais (incm_dados):
  contratos do Portal BASE e fornecedores BASE + SABI; pedidos e comentários gravados no Supabase
  (incm_estado_ler / incm_estado_gravar). Sem sessão válida as funções não devolvem dados.

Uso: python preventive-report/construir_pagina.py
"""
import json, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
MOCKUP = os.path.join(AQUI, "..", "3 - Mockups", "portal-analise-preventiva-incm.html")
SAIDA = os.path.join(AQUI, "index.html")
URL = "https://liaaiosykesmmfrvausv.supabase.co"
CHAVE = "sb_publishable_Z2xBi8qtciQmZyc302DTmQ_r0epf0SV"   # chave pública: sozinha não dá acesso a dados


def limpar_texto(s):
    s = s.replace(" · ", " - ")
    # separadores "·" no início de textos e entre elementos
    s = re.sub(r"([>'\"`])·\s?", r"\1", s)
    s = re.sub(r'<div class="demo-flag">.*?</div>', '<div class="demo-flag">Ambiente de testes</div>', s, count=1, flags=re.S)
    return s


CABECA_BASE = """<script>
/* Utilizador da sessão (definido após a entrada) */
window.USER_NOME = function () { return window.INCM_USER || 'Utilizador'; };
/* Unidade orgânica requisitante: um pedido pode ter várias (lista); pedidos antigos têm só uma (texto) */
window.UN_LIST = function (u) { return Array.isArray(u) ? u.filter(Boolean) : (u ? [u] : []); };
window.UN_TEM = function (u, k) { return window.UN_LIST(u).indexOf(k) >= 0; };
window.UN_NOMES = function (u) { var l = window.UN_LIST(u).map(function (k) { return (typeof UNIDADES !== 'undefined' && UNIDADES[k]) || k; }); return l.length ? l.join(', ') : '-'; };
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
  table tr:has(details.rel-det[open]) > td{vertical-align:top}
  .ss-pop{z-index:3000}
  @media screen{
    .rt{scroll-margin-top:200px}
    .rt-b > .grid.g32{grid-template-columns:1fr !important;gap:14px}
    .rt-b > .grid.g32 > div:not(.tbl-wrap){background:var(--surface-2,#F8FAFC);border:1px solid var(--line,#E2E8F0);border-radius:14px;padding:16px 18px 8px}
    .rt-b > .grid.g32 > div:not(.tbl-wrap) svg.chart{width:100%;max-width:620px;height:auto;display:block;overflow:visible}
    .rt-b .why{margin-top:14px}
    .rt-b td.lim-col,.rt-b th.lim-col{display:none}
  }
  .modal{position:relative}
  .modal > .x-fechar{position:absolute;top:14px;right:14px;width:34px;height:34px;border-radius:50%;border:1px solid var(--line,#E2E8F0);background:#fff;color:var(--text,#0F172A);font-size:15px;line-height:1;cursor:pointer;display:grid;place-items:center;z-index:2}
  .modal > .x-fechar:hover{background:var(--secondary-50,#EEF4FF);color:var(--primary,#00338D)}
  .modal > .x-fechar + *{padding-right:44px}
  .ms-pop,.ac-list{z-index:3000!important}
  .form-foot .ff-dir .btn.ghost{background:transparent}
  @media screen and (max-width:760px){ .form-foot .ff-esq,.form-foot .ff-dir{justify-content:space-between;flex-wrap:wrap} }
  .ss-pop label.ss-op{justify-content:flex-start}
  .ss-pop label.ss-op input[type=checkbox]{width:16px;height:16px;margin:0;padding:0;flex:none;accent-color:var(--primary,#00338D)}
  details.rel-det{min-width:150px}
  details.rel-det>summary{cursor:pointer;font-weight:600;color:var(--primary,#00338D);list-style:none;white-space:nowrap}
  details.rel-det>summary::-webkit-details-marker{display:none}
  details.rel-det>summary::before{content:'▸ ';color:var(--muted,#64748B)}
  details.rel-det[open]>summary::before{content:'▾ '}
  details.rel-det ul{margin:8px 0 0;padding:0;list-style:none;display:grid;gap:8px;min-width:280px}
  details.rel-det li{font-size:12.5px;line-height:1.4;border-left:2px solid var(--line,#E2E8F0);padding-left:8px}
  details.rel-det li b{display:block;font-weight:600}
  details.rel-det li span{display:block;color:var(--muted,#64748B)}
  details.rel-det li em{font-style:normal;font-weight:600;color:var(--text,#0F172A)}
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

  /* uma nova tentativa automática em falhas temporárias (rede, 5xx, tempo excedido); nunca em sessão inválida */
  var rpc = function (fn, corpo, n) {
    return rpc1(fn, corpo).catch(function (e) {
      if (e.sessao || (n || 0) >= 2) throw e;
      return new Promise(function (ok) { setTimeout(ok, 800 * ((n || 0) + 1)); }).then(function () { return rpc(fn, corpo, (n || 0) + 1); });
    });
  };
  var rpc1 = function (fn, corpo) {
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
    CAE_TXT['-'] = '';
    fs.forEach(function (f) {
      var k = exe[f.id] || { n: 0, moc: 0, comp: 0, inc: 0, pro: 0, rev: 0, np: 0, nt: 0 };
      var bg = f.bg || {};
      SUP.push({ id: f.id, nome: f.nome || f.nif, nif: f.nif, criacao: f.criacao || null, cae: (f.cae && f.cae.length) ? f.cae : ['-'], concelho: f.concelho || '',
        objeto: f.objeto || '', emp: f.emp || {}, fat: f.fat || {}, socios: f.socios || [], gestao: f.gestao || [], ents: f.ents || [],
        bg: { n: 0, valor: 0, mat: 0, urg: 0,
              k: { n: k.n, moc: k.moc, comp: k.comp, inc: k.inc, pro: k.pro, rev: k.rev,
                   dP: k.np ? Math.round(k.sp / k.np * 10) / 10 : 0, dT: k.nt ? Math.round(k.st / k.nt * 10) / 10 : 0 } } });
      if (f.caeTxt && f.cae && f.cae[0] && !CAE_TXT[f.cae[0]]) CAE_TXT[f.cae[0]] = f.caeTxt;
    });
    /* entidades adjudicatárias ou convidadas pela INCM: só estas entram nas listas e nas relações */
    var part = {}; CT.forEach(function (c) { if (c.adj) part[c.adj] = 1; c.conv.forEach(function (x) { part[x] = 1; }); });
    var tem = {}; SUP.forEach(function (s) { tem[s.id] = 1; });
    var fora = [];
    var minima = function (id) {
      if (!id || tem[id]) return; tem[id] = 1;
      var semNif = id.indexOf('N:') === 0;
      var f = { id: id, nome: semNif ? id.slice(2) : id, nif: semNif ? '' : id, criacao: null, cae: ['-'], concelho: '', objeto: '',
        emp: {}, fat: {}, socios: [], gestao: [], ents: [], bg: { n: 0, valor: 0, mat: 0, urg: 0, k: exe[id] ? { n: exe[id].n, moc: exe[id].moc, comp: exe[id].comp, inc: 0, pro: exe[id].pro, rev: exe[id].rev, dP: 0, dT: 0 } : { n: 0, moc: 0, comp: 0, inc: 0, pro: 0, rev: 0, dP: 0, dT: 0 } } };
      if (part[id]) SUP.push(f); else fora.push(f);   /* concorrentes que nunca foram adjudicatários nem convidados */
    };
    CT.forEach(function (c) { minima(c.adj); c.conv.forEach(minima); c.prop.forEach(minima); });
    /* procedimentos em que cada entidade foi fornecedora ou convidada (para as entidades relacionadas) */
    var pe = {};
    CT.forEach(function (c) {
      var o = { obj: c.objeto, data: c.data };
      if (c.adj) (pe[c.adj] = pe[c.adj] || { adj: [], conv: [] }).adj.push(o);
      c.conv.forEach(function (x) { if (x !== c.adj) (pe[x] = pe[x] || { adj: [], conv: [] }).conv.push(o); });
    });
    Object.keys(pe).forEach(function (k) { ['adj', 'conv'].forEach(function (t) { pe[k][t].sort(function (a, b) { return a.data < b.data ? 1 : -1; }); }); });
    window.PROCS_ENT = pe;
    Object.keys(SUPM).forEach(function (k) { delete SUPM[k]; });
    SUP.forEach(function (s) { SUPM[s.id] = s; });
    fora.forEach(function (s) { SUPM[s.id] = s; });

    PEDIDOS = (est && Array.isArray(est.pedidos)) ? est.pedidos : [];
    CHAT = (est && est.chat && typeof est.chat === 'object') ? est.chat : {};
    Object.keys(RES).forEach(function (k) { delete RES[k]; });
  };

  /* ---------- entidades relacionadas: número recolhido; ao abrir, ligação e procedimentos na INCM ---------- */
  window.relDet = function (rel, comLigacao) {
    if (!rel || !rel.length) return '-';
    var e = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
    var d = function (x) { return x ? x.slice(0, 10).split('-').reverse().join('/') : ''; };
    var lista = function (a) { return a.slice(0, 5).map(function (x) { return e(x.obj) + (x.data ? ' (' + d(x.data) + ')' : ''); }).join('; ') + (a.length > 5 ? '; e mais ' + (a.length - 5) : ''); };
    return '<details class="rel-det"><summary>' + rel.length + (rel.length === 1 ? ' entidade' : ' entidades') + '</summary><ul>' + rel.map(function (r) {
      var s = SUPM[r.id], p = (window.PROCS_ENT || {})[r.id] || { adj: [], conv: [] }, nome = e(s ? s.nome : r.id);
      if (comLigacao) nome = '<a href="javascript:void(0)" onclick="var m=this.closest(\'.modal-bg\'); if(m) m.remove(); openFicha(\'' + r.id + '\')">' + nome + '</a>';
      return '<li><b>' + nome + '</b><span class="rel-via">via ' + e(r.who.join(', ')) + '</span>' +
        (p.adj.length ? '<span><em>Fornecedor em:</em> ' + lista(p.adj) + '</span>' : '') +
        (p.conv.length ? '<span><em>Convidado em:</em> ' + lista(p.conv) + '</span>' : '') + '</li>';
    }).join('') + '</ul></details>';
  };

  /* ---------- listas abertas: camada própria por cima da página, junto ao campo (abre para cima se não houver espaço) ---------- */
  /* listas abertas fecham ao mudar de ecrã (ficam no body, por cima de tudo) */
  window.addEventListener('hashchange', function () { document.querySelectorAll('.ss-pop, .ms-pop').forEach(function (x) { x.remove(); }); document.querySelectorAll('.ac-list').forEach(function (x) { x.classList.add('hidden'); }); });
  window.colocarPop = function (pop, campo) {
    var pos = function () {
      if (!document.body.contains(pop)) { window.removeEventListener('scroll', pos, true); window.removeEventListener('resize', pos); return; }
      var r = campo.getBoundingClientRect(), baixo = window.innerHeight - r.bottom, cima = r.top;
      pop.style.position = 'fixed'; pop.style.zIndex = '3000'; pop.style.left = r.left + 'px'; pop.style.width = r.width + 'px'; pop.style.right = 'auto';
      if (baixo < 280 && cima > baixo) { pop.style.top = 'auto'; pop.style.bottom = (window.innerHeight - r.top + 4) + 'px'; pop.style.maxHeight = Math.min(340, cima - 16) + 'px'; }
      else { pop.style.bottom = 'auto'; pop.style.top = (r.bottom + 4) + 'px'; pop.style.maxHeight = Math.min(340, baixo - 16) + 'px'; }
    };
    document.body.appendChild(pop); pos();
    window.addEventListener('scroll', pos, true); window.addEventListener('resize', pos);
  };

  /* ---------- listas de seleção múltipla: campo com pesquisa e caixas de seleção ---------- */
  var multi = function (sel) {
    if (sel.dataset.ms2) return; sel.dataset.ms2 = '1';
    var caixa = document.createElement('div'); caixa.className = 'ss';
    sel.parentNode.insertBefore(caixa, sel); caixa.appendChild(sel); sel.style.display = 'none';
    var campo = document.createElement('div'); campo.className = (sel.className || '') + ' ss-campo'; campo.tabIndex = 0; caixa.insertBefore(campo, sel);
    var mostrar = function () {
      var s = [].filter.call(sel.options, function (o) { return o.selected; }).map(function (o) { return o.text; });
      campo.textContent = s.length ? s.join(', ') : (sel.dataset.placeholder || 'Selecione…');
      campo.style.color = s.length ? '' : 'var(--muted,#64748B)';
    };
    mostrar();
    var pop = null;
    var fechar = function () { if (pop) { pop.remove(); pop = null; } };
    campo.addEventListener('click', function (e) {
      e.stopPropagation();
      if (pop) return fechar();
      document.querySelectorAll('.ss-pop').forEach(function (p) { p.remove(); });
      pop = document.createElement('div'); pop.className = 'ss-pop';
      pop.innerHTML = '<input type="search" placeholder="Pesquisar…" aria-label="Pesquisar opções"><div class="ss-lista"></div>';
      window.colocarPop(pop, campo);
      var busca = pop.querySelector('input'), lista = pop.querySelector('.ss-lista');
      var norm = function (t) { return (t || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); };
      var desenhar = function () {
        var q = norm(busca.value);
        lista.innerHTML = [].map.call(sel.options, function (o, i) {
          if (q && norm(o.text).indexOf(q) < 0) return '';
          return '<label class="ss-op" style="display:flex;gap:8px;align-items:center"><input type="checkbox" data-i="' + i + '"' + (o.selected ? ' checked' : '') + '>' + o.text.replace(/</g, '&lt;') + '</label>';
        }).join('') || '<div class="ss-vazio">Sem resultados</div>';
      };
      desenhar(); busca.focus();
      busca.addEventListener('input', desenhar);
      lista.addEventListener('change', function (ev) {
        var cb = ev.target; if (!cb.dataset.i) return;
        sel.options[+cb.dataset.i].selected = cb.checked; mostrar();
        sel.dispatchEvent(new Event('change', { bubbles: true }));
      });
      pop.addEventListener('click', function (ev) { ev.stopPropagation(); });
    });
    document.addEventListener('click', fechar);
  };
  new MutationObserver(function () { document.querySelectorAll('select[multiple]').forEach(multi); }).observe(document.body, { childList: true, subtree: true });

  /* ---------- procedimentos com a INCM de uma entidade (fornecedor ou convidado) ---------- */
  window.procINCM = function (id) {
    return CT.filter(function (c) { return c.adj === id || c.conv.indexOf(id) >= 0; })
      .map(function (c) { return { c: c, papel: c.adj === id ? 'Fornecedor' : 'Convidado' }; })
      .sort(function (a, b) { return a.c.data < b.c.data ? 1 : -1; });
  };

  /* ---------- formulário: escolher qualquer empresa (base SABI) ou um NIF novo ---------- */
  var EXTRA = {}, ultimaQ = '';
  window.procurarEmpresas = function (q, depois) {
    q = (q || '').trim(); if ((window.TODAS && window.TODAS.length) || q.length < 2 || q === ultimaQ || !sessao) return; ultimaQ = q;
    rpc('incm_empresa_procurar', { p_token: sessao.token, p_q: q }).then(function (r) {
      (r || []).forEach(function (e) { EXTRA[e.id] = e; });
      if (depois) depois();
    }).catch(function () {});
  };
  window.fontesFornecedor = function (q) {
    var sa = function (x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); };
    var t = sa(q).trim(), out = [], vistos = {};
    var inc = {}; SUP.forEach(function (x) { inc[x.id] = 1; });
    var dt = function (d) { return d ? String(d).slice(8, 10) + '/' + String(d).slice(5, 7) + '/' + String(d).slice(0, 4) : ''; };
    var add = function (e) {
      if (vistos[e.id] || F.forn.indexOf(e.id) >= 0) return; vistos[e.id] = 1;
      out.push({ v: e.id, h: '<span>' + esc(e.nome) + ' <span class="muted" style="font-size:11px">' + (inc[e.id] ? 'com procedimentos INCM' : 'sem procedimentos INCM') + '</span>' +
        '<br><span class="muted" style="font-size:11px">Última prestação de contas: ' + (e.contas ? dt(e.contas) : 'sem informação') + '</span></span><span class="muted mono">' + esc(e.nif || '') + '</span>' });
    };
    /* só entidades ativas no SABI (lista completa; enquanto carrega, a pesquisa no servidor, também só ativas) */
    var todos = (window.TODAS && window.TODAS.length) ? window.TODAS : Object.keys(EXTRA).map(function (k) { return EXTRA[k]; });
    for (var k = 0; k < todos.length && out.length < 60; k++) {
      var e = todos[k]; if (!t || sa(e.nome + ' ' + (e.nif || '')).indexOf(t) >= 0) add(e);
    }
    if (/^\d{9}$/.test(t) && !out.some(function (o) { return o.v === t; }) && !SUPM[t]) out.push({ v: 'NIF:' + t, h: '<span>Usar o NIF ' + t + ' (não está entre as entidades ativas da base)</span><span class="muted mono">' + t + '</span>' });
    return out;
  };
  /* CPV: catálogo completo (cpv.json, todos os contratos do Portal BASE) com pesquisa por código ou descrição, sem acentos */
  window.carregarCPV = function () {
    return fetch('cpv.json').then(function (r) { return r.json(); }).then(function (l) {
      var tem = {}; CPV.forEach(function (c) { tem[c[0]] = 1; });
      l.forEach(function (c) { if (!tem[c[0]]) CPV.push(c); });
      CPV.sort(function (x, y) { return x[0] < y[0] ? -1 : 1; });
      window.CPV_NORM = null;
    }).catch(function () {});
  };
  window.fontesCPV = function (q, inp) {
    var sa = function (x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); };
    if (inp && F.cpv && q === F.cpv + ' - ' + cpvName(F.cpv)) q = '';
    if (!window.CPV_NORM || window.CPV_NORM.length !== CPV.length) window.CPV_NORM = CPV.map(function (c) { return sa(c[0] + ' ' + c[1]); });
    var t = sa(q).trim().split(/\s+/).filter(Boolean), out = [], usados = {};
    CT.forEach(function (c) { if (c.cpv) usados[c.cpv] = (usados[c.cpv] || 0) + 1; });
    var cand = [];
    for (var k = 0; k < CPV.length; k++) {
      var n = window.CPV_NORM[k];
      if (t.every(function (w) { return n.indexOf(w) >= 0; })) cand.push(k);
    }
    /* primeiro os CPV já usados pela INCM, depois os restantes por código */
    var frase = t.join(' '), pc = function (k) { var n = window.CPV_NORM[k]; return (frase && n.indexOf(frase) >= 0 ? 2 : 0) + (frase && n.indexOf(frase) === 0 ? 1 : 0); };
    cand.sort(function (x, y) { return pc(y) - pc(x) || (usados[CPV[y][0]] || 0) - (usados[CPV[x][0]] || 0) || x - y; });
    cand.slice(0, 80).forEach(function (k) { var c = CPV[k];
      out.push({ v: c[0], h: '<span><b class="mono">' + c[0] + '</b> ' + esc(c[1]) + (usados[c[0]] ? ' <span class="muted" style="font-size:11px;white-space:nowrap">(usado pela INCM)</span>' : '') + '</span>' }); });
    if (cand.length > 80) out.push({ v: '', h: '<span class="muted">Mais ' + (cand.length - 80).toLocaleString('pt-PT') + ' resultados; escreva para filtrar</span>' });
    return out;
  };
  window.escolherFornecedor = function (i, v) {
    var fim = function (id) { F.forn[i] = id; drawForm(); };
    if (v.indexOf('NIF:') === 0) {
      var nif = v.slice(4);
      if (!SUPM[nif]) SUPM[nif] = { id: nif, nome: 'NIF ' + nif, nif: nif, criacao: null, cae: ['-'], concelho: '', objeto: '', emp: {}, fat: {}, socios: [], gestao: [], ents: [], bg: { n: 0, valor: 0, mat: 0, urg: 0, k: { n: 0, moc: 0, comp: 0, inc: 0, pro: 0, rev: 0, dP: 0, dT: 0 } } };
      return fim(nif);
    }
    if (SUPM[v] && SUP.some(function (x) { return x.id === v; })) return fim(v);
    rpc('incm_empresa_ficha', { p_token: sessao.token, p_nif: v }).then(function (f) {
      var t = (window.TODAS || []).find(function (x) { return x.id === v; });
      var e = f || EXTRA[v] || t || { id: v, nif: v, nome: 'NIF ' + v };
      SUPM[v] = { id: v, nome: e.nome || v, nif: e.nif || v, contas: e.contas || (t && t.contas) || null, criacao: e.criacao || null, cae: (e.cae && e.cae.length) ? e.cae : ['-'], concelho: e.concelho || '',
        objeto: e.objeto || '', emp: e.emp || {}, fat: e.fat || {}, socios: e.socios || [], gestao: e.gestao || [], ents: [],
        bg: { n: 0, valor: 0, mat: 0, urg: 0, k: { n: 0, moc: 0, comp: 0, inc: 0, pro: 0, rev: 0, dP: 0, dT: 0 } } };
      if (e.caeTxt && SUPM[v].cae[0] && !CAE_TXT[SUPM[v].cae[0]]) CAE_TXT[SUPM[v].cae[0]] = e.caeTxt;
      fim(v);
    }).catch(function () { fim(v); });
  };

  /* ---------- janelas: cruz no canto superior direito e fecho com Escape ---------- */
  var fecharJanela = function (bg) { var x = [].find.call(bg.querySelectorAll('button'), function (b) { return /✕/.test(b.textContent); }); if (x) x.click(); else bg.remove(); };
  new MutationObserver(function () {
    document.querySelectorAll('.modal-bg .modal').forEach(function (m) {
      if (m.querySelector(':scope > .x-fechar')) return;
      [].forEach.call(m.querySelectorAll('button'), function (b) { if (/^\s*✕\s*Fechar\s*$/.test(b.textContent)) b.style.display = 'none'; });
      var x = document.createElement('button'); x.type = 'button'; x.className = 'x-fechar'; x.setAttribute('aria-label', 'Fechar'); x.textContent = '✕';
      x.addEventListener('click', function () { var bg = m.closest('.modal-bg'); var antigo = [].find.call(m.querySelectorAll('button'), function (b) { return /^\s*✕\s*Fechar\s*$/.test(b.textContent); }); if (antigo) antigo.click(); else if (bg) bg.remove(); });
      m.insertBefore(x, m.firstChild);
    });
  }).observe(document.body, { childList: true, subtree: true });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var pops = document.querySelectorAll('.ss-pop, .ms-pop'); if (pops.length) { pops.forEach(function (p) { p.remove(); }); return; }
    var ac = document.querySelector('.ac-list:not(.hidden)'); if (ac) { ac.classList.add('hidden'); return; }
    var nv = document.querySelector('.nv2-panel.nv2-open'); if (nv) { nv.classList.remove('nv2-open'); return; }
    var pf = document.querySelector('.konh-sub.open'); if (pf) { pf.classList.remove('open'); return; }
    var bgs = document.querySelectorAll('.modal-bg'); if (bgs.length) { fecharJanela(bgs[bgs.length - 1]); return; }
    var chat = document.getElementById('chatPanel'); if (chat && typeof closeChat === 'function') closeChat();
  });

  /* ---------- números no ecrã: espaço nos milhares em todos os inteiros com 4+ algarismos ---------- */
  /* exclui anos (1900-2100), NIF (9 algarismos), códigos (CPV, CAE, postal, n.º de pedido) e campos de código */
  var NUMRE = /(^|[^\d  .,:\/\-#A-Za-z])(\d{4,7})(?![\d  .,:\/\-A-Za-z])/g;
  var formatarTexto = function (txt) {
    txt = txt.replace(/NaN(\s*(×|x|m|meses|anos|%))?/g, '-');   /* valor em falta */
    return txt.replace(NUMRE, function (m, a, n, pos, todo) {
      var v = +n; if (n.length === 4 && v >= 1900 && v <= 2100) return m;
      if (/(CAE|CPV|NIF|NIPC|ID|n\.º|N\.º)\s*$/.test(todo.slice(Math.max(0, pos - 8), pos + a.length))) return m;
      return a + v.toLocaleString('pt-PT');
    });
  };
  var formatarNumeros = function (raiz) {
    var w = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT, { acceptNode: function (t) {
      var e = t.parentElement; if (!e || !/\d{4}|NaN/.test(t.nodeValue)) return NodeFilter.FILTER_REJECT;
      if (e.closest('script, style, textarea, input, select, option, code, .mono, [data-sem-formato], .ss-campo')) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT; } });
    var n, l = []; while ((n = w.nextNode())) l.push(n);
    l.forEach(function (t) { var v = formatarTexto(t.nodeValue); if (v !== t.nodeValue) t.nodeValue = v; });
  };
  var agNum = false;
  new MutationObserver(function () { if (agNum) return; agNum = true; requestAnimationFrame(function () { agNum = false; formatarNumeros(document.body); }); })
    .observe(document.body, { childList: true, subtree: true });

  /* ---------- relatório: download direto em PDF (uma página A4 horizontal por página do relatório) ---------- */
  var carregarScript = function (src) { return new Promise(function (ok, erro) { if (document.querySelector('script[src="' + src + '"]')) return ok(); var e = document.createElement('script'); e.src = src; e.onload = ok; e.onerror = erro; document.head.appendChild(e); }); };
  window.descarregarPDF = function (fr, p, btn) {
    var doc = fr.contentDocument, viewer = doc && doc.getElementById('viewer');
    var paginas = doc ? [].slice.call(doc.querySelectorAll('.pp')) : [];
    if (!paginas.length) return;
    var txt = btn ? btn.innerHTML : ''; if (btn) { btn.disabled = true; btn.textContent = 'A gerar PDF'; }
    var zoomAntes = viewer ? viewer.style.zoom : ''; if (viewer) viewer.style.zoom = 1;
    var sombra = paginas.map(function (pg) { var a = pg.style.boxShadow; pg.style.boxShadow = 'none'; return a; });
    var repor = function () { if (viewer) viewer.style.zoom = zoomAntes; paginas.forEach(function (pg, i) { pg.style.boxShadow = sombra[i]; }); if (btn) { btn.disabled = false; btn.innerHTML = txt; } };
    Promise.all([carregarScript('https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js'), carregarScript('https://cdn.jsdelivr.net/npm/jspdf@2.5.1/dist/jspdf.umd.min.js')])
      .then(function () {
        var pdf = new window.jspdf.jsPDF({ orientation: 'landscape', unit: 'mm', format: 'a4', compress: true });
        return paginas.reduce(function (cadeia, pg, i) {
          return cadeia.then(function () {
            return window.html2canvas(pg, { scale: 2, backgroundColor: '#ffffff', useCORS: true, logging: false }).then(function (cv) {
              if (i) pdf.addPage('a4', 'landscape');
              pdf.addImage(cv.toDataURL('image/jpeg', 0.92), 'JPEG', 0, 0, 297, 210);
            });
          });
        }, Promise.resolve()).then(function () { pdf.save('INCM_Dashboard_' + String(p.id).replace(/\//g, '-') + '.pdf'); });
      })
      .then(function () { repor(); if (typeof toast === 'function') toast('PDF descarregado'); })
      .catch(function () { repor(); if (typeof toast === 'function') toast('Não foi possível gerar o PDF. Verifique a ligação e tente de novo.'); });
  };

  /* ---------- rotinas: a coluna "Limiares" repete os cartões de critério; fica escondida no ecrã ---------- */
  new MutationObserver(function () {
    document.querySelectorAll('.rt-b table.t').forEach(function (t) {
      if (t.dataset.limOk) return; t.dataset.limOk = '1';
      t.querySelectorAll('th').forEach(function (th) { if (th.textContent.trim().toLowerCase() === 'limiares') th.classList.add('lim-col'); });
      t.querySelectorAll('td').forEach(function (td) { var x = td.textContent.toLowerCase(); if (x.indexOf('amarelo') >= 0 && x.indexOf('laranja') >= 0) td.classList.add('lim-col'); });
    });
  }).observe(document.body, { childList: true, subtree: true });

  /* ---------- aplicação instalável (service worker) ---------- */
  if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(function () {});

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
      var falta = []; var naLista = {}; SUP.forEach(function (x) { naLista[x.id] = 1; });
      PEDIDOS.forEach(function (pd) { (pd.forn || []).forEach(function (id) { if (id && !naLista[id] && falta.indexOf(id) < 0) falta.push(id); }); });
      return Promise.all(falta.map(function (id) {
        return rpc('incm_empresa_ficha', { p_token: sessao.token, p_nif: id }).then(function (e) {
          e = e || { id: id, nif: id, nome: 'NIF ' + id };
          SUPM[id] = { id: id, nome: (e.nome && !/^\d+$/.test(e.nome)) ? e.nome : 'NIF ' + id, nif: e.nif || id, criacao: e.criacao || null, cae: (e.cae && e.cae.length) ? e.cae : ['-'], concelho: e.concelho || '',
            objeto: e.objeto || '', emp: e.emp || {}, fat: e.fat || {}, socios: e.socios || [], gestao: e.gestao || [], ents: [],
            bg: { n: 0, valor: 0, mat: 0, urg: 0, k: { n: 0, moc: 0, comp: 0, inc: 0, pro: 0, rev: 0, dP: 0, dT: 0 } } };
        }).catch(function () {});
      })).then(function () { fecharEcra(); route();
        carregarCPV();
        rpc('incm_empresas_lista', { p_token: sessao.token }).then(function (l) {
          window.TODAS = (l || []).map(function (x) { return { id: x[0], nif: x[0], nome: x[1], contas: x[2] }; });
        }).catch(function () {});
      });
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
    ('function hbar(items, o={}){\n  const W=o.w||560, lw=o.lw||190,', "function hbar(items, o={}){ items = items.map(it=>isFinite(it.value)?it:Object.assign({},it,{value:0,vlabel:'-'}));\n  const W=o.w||560, lw=o.lw||230,"),
    ("${esc(trunc(it.label,o.tl||28))}", "${esc(trunc(it.label,o.tl||30))}"),
    ("<td class=\"r\">${r.m<24?Math.max(0,Math.floor(r.m))+' meses':(r.m/12).toLocaleString('pt-PT',{maximumFractionDigits:1})+' anos'}</td>",
     "<td class=\"r\">${!isFinite(r.m)?'-':r.m<24?Math.max(0,Math.floor(r.m))+' meses':(r.m/12).toLocaleString('pt-PT',{maximumFractionDigits:1})+' anos'}</td>"),
]:
    assert a in s, a[:60]
    s = s.replace(a, b)

for a, b in [
    ('<div class="brand-mark" style="width:30px;height:30px;font-size:9px">INCM</div><b>DASHBOARD DE ANÁLISE PREVENTIVA', '<img src="${INCM_LOGO_PDF}" alt="INCM" style="height:22px;width:auto;display:block"><b>DASHBOARD DE ANÁLISE PREVENTIVA'),
    ("el.querySelector('#pvdl').onclick=()=>{ toast('Na janela de impressão escolha \"Guardar como PDF\"'); fr.contentWindow.focus(); fr.contentWindow.print(); };",
     "el.querySelector('#pvdl').onclick=(ev)=>descarregarPDF(fr, p, ev.currentTarget);"),
]:
    assert a in s, a[:60]
    s = s.replace(a, b)

for a, b in [
    ('<div class="card" style="margin:0"><h3>Principais entidades adjudicantes (BaseGov)</h3>${bgTop(s).length?`<table class="t"><thead><tr><th>Entidade</th><th class="r">Contratos</th><th class="r">Valor</th></tr></thead><tbody>${bgTop(s).map(x=>`<tr><td>${esc(x.ent)}</td><td class="r">${x.n}</td><td class="r num">${keur(x.v)}</td></tr>`).join(\'\')}</tbody></table><div class="hint">${s.bg.mat+s.bg.urg} contratos por critério material/urgência (${pctf((s.bg.mat+s.bg.urg)/s.bg.n*100)})</div>`:\'<div class="muted">Sem contratos no BaseGov.</div>\'}</div>', ''),
    ("function bgTotal(s){ return s.bg.n + CT.filter(c=>c.adj===s.id).length; }", "function bgTotal(s){ return procINCM(s.id).length; }"),
    ("procedimentos no BaseGov (geral)", "procedimentos com a INCM"),
    ("os procedimentos no BaseGov e as entidades relacionadas", "os procedimentos com a INCM e as entidades relacionadas"),
]:
    assert a in s, a[:60]
    s = s.replace(a, b)
for a, b in [
    ("partes relacionadas, faturação, objeto social, BaseGov e procedimentos com a INCM", "partes relacionadas, faturação, objeto social e procedimentos com a INCM"),
    ("Tipo de procedimento diferente do histórico BaseGov para o mesmo objeto", "Tipo de procedimento diferente do histórico da INCM para o mesmo objeto"),
    ("Base de compras INCM (execução); BaseGov", "Base de compras INCM (execução, Portal BASE)"),
    ("Base de compras INCM (convites, propostas e concorrentes); BaseGov", "Base de compras INCM (convites, propostas e concorrentes, Portal BASE)"),
    ("Dados do pedido; BaseGov; base de compras INCM", "Dados do pedido; base de compras INCM (Portal BASE)"),
    ("Base de compras INCM + BaseGov", "Base de compras INCM (Portal BASE)"),
    ("BaseGov + base de compras INCM", "Base de compras INCM (Portal BASE)"),
    ("BaseGov; base de compras INCM", "Base de compras INCM (Portal BASE)"),
    ("Inconsistências entre o procedimento, o BaseGov e a fundamentação", "Inconsistências entre o procedimento, o histórico da INCM e a fundamentação"),
    ("Testes de coerência legal (CCP) e histórica (BaseGov/INCM)", "Testes de coerência legal (CCP) e histórica (INCM)"),
    ("Pedido + BaseGov + base de compras + CCP", "Pedido + base de compras INCM + CCP"),
    ("BaseGov (contratos públicos dos operadores económicos)", "Portal BASE (contratos públicos da INCM)"),
]:
    s = s.replace(a, b)

for a, b in [
    ("const ci=$('#cpvIn'); if(ci) autocomplete(ci, $('#cpvList'), q=>CPV.filter(c=>(c[0]+' '+c[1]).toLowerCase().includes(q.toLowerCase())).slice(0,10).map(c=>({v:c[0], h:`<span><b class=\"mono\">${c[0]}</b> ${esc(c[1])}</span>`})), v=>{F.cpv=v; drawForm();});",
     "const ci=$('#cpvIn'); if(ci) autocomplete(ci, $('#cpvList'), q=>fontesCPV(q, ci), v=>{ if(!v) return; F.cpv=v; drawForm(); });"),
    ("autocomplete(inp, inp.nextElementSibling, q=>SUP.filter(s=>(s.nome+' '+s.nif).toLowerCase().includes(q.toLowerCase()) && !F.forn.includes(s.id)).sort((a,b)=>a.nome.localeCompare(b.nome,'pt')).slice(0,8).map(s=>({v:s.id, h:`<span>${esc(s.nome)}</span><span class=\"muted mono\">${s.nif}</span>`})), v=>{F.forn[i]=v; drawForm();});",
     "autocomplete(inp, inp.nextElementSibling, q=>{ procurarEmpresas(q, ()=>inp.dispatchEvent(new Event('input'))); return fontesFornecedor(q); }, v=>escolherFornecedor(i, v));"),
]:
    assert a in s, a[:60]
    s = s.replace(a, b)

for a, b in [
    ('<div class="form-foot"><div style="display:flex;gap:8px">${FSTEP>0?`<button class="btn" onclick="FSTEP--;drawForm()">${IC.back} ${STEPS[FSTEP-1]}</button>`:\'\'}${FSTEP<STEPS.length-1?`<button class="btn" onclick="FSTEP++;drawForm()">${STEPS[FSTEP+1]} ›</button>`:\'\'}</div>\n    <div style="display:flex;gap:8px;align-items:center"><span class="muted hint-miss" style="font-size:12px">${missTxt()}</span><button class="btn" onclick="saveForm()">${IC.save}Guardar</button><button class="btn pri" onclick="submitForm()" ${missing().length?\'disabled\':\'\'}>Submeter ${IC.send}</button></div></div>', '<div class="form-foot"><div class="ff-esq" style="display:flex;gap:10px;align-items:center"><button class="btn" onclick="saveForm()">${IC.save}Guardar rascunho</button><span class="muted hint-miss" style="font-size:12px">${missTxt()}</span></div><div class="ff-dir" style="display:flex;gap:8px;align-items:center">${FSTEP>0?`<button class="btn ghost" onclick="FSTEP--;drawForm()">${IC.back} ${STEPS[FSTEP-1]}</button>`:\'\'}${FSTEP<STEPS.length-1?`<button class="btn pri" onclick="FSTEP++;drawForm()">${STEPS[FSTEP+1]} ›</button>`:\'\'}<button id="btnSubmeter" class="btn ${FSTEP<STEPS.length-1?\'\':\'pri\'}" onclick="submitForm()" ${missing().length?\'disabled\':\'\'}>Submeter ${IC.send}</button></div></div>'),
    ("document.querySelector('.form-foot .btn.pri')", "document.querySelector('#btnSubmeter')"),
]:
    assert a in s, a[:50]
    s = s.replace(a, b)

for a, b in [
    ('<select class="inp" data-k="un"><option value="">Selecione…</option>', '<select class="inp" data-k="un" multiple data-placeholder="Selecione uma ou mais unidades">'),
    ("${F.un===k?'selected':''}", "${UN_TEM(F.un,k)?'selected':''}"),
    ("let v = el.value; if(el.dataset.num)", "let v = el.multiple ? [...el.selectedOptions].map(o=>o.value) : el.value; if(el.dataset.num)"),
    ("['Unidade orgânica',UNIDADES[F.un]||'-']", "['Unidade orgânica',esc(UN_NOMES(F.un))]"),
    ("['Unidade orgânica',UNIDADES[p.un]||'-']", "['Unidade orgânica',esc(UN_NOMES(p.un))]"),
    ("${UNIDADES[r.p.un]||'-'}", "${esc(UN_NOMES(r.p.un))}"),
    ("inF(AF.un,p.un)", "(!AF.un.length || UN_LIST(p.un).some(x=>AF.un.includes(x)))"),
    ("if(c.un===p.un){ sc+=20;", "if(UN_TEM(p.un,c.un)){ sc+=20;"),
    ("[...new Set(resU.map(r=>r.p.un).filter(Boolean))]", "[...new Set(resU.flatMap(r=>UN_LIST(r.p.un)))]"),
    ("resU.filter(r=>r.p.un===k)", "resU.filter(r=>UN_TEM(r.p.un,k))"),
    ("function nextId(){ const n = Math.max(...PEDIDOS.map(p=>+p.id.split('/')[1]))+1; return 'PAP-2026/'+String(n).padStart(3,'0'); }",
     "function nextId(){ const ano = TODAY.slice(0,4); const ns = PEDIDOS.map(p=>+String(p.id||'').split('/')[1]).filter(x=>isFinite(x)); const n = (ns.length ? Math.max(...ns) : 0) + 1; return 'PAP-'+ano+'/'+String(n).padStart(3,'0'); }"),
]:
    assert a in s, a[:70]
    s = s.replace(a, b)

for a, b in [
    ("<td>${relatedOf(s.id).map(r=>esc(SUPM[r.id].nome)).join('<br>')||'-'}</td>", "<td>${relDet(relatedOf(s.id))}</td>"),
    ("${rel.map(r=>`<a href=\"javascript:void(0)\" onclick=\"this.closest('.modal-bg').remove();openFicha('${r.id}')\">${esc(SUPM[r.id].nome)}</a> - via ${esc(r.who.join(', '))}`).join('<br>')}", "${relDet(rel, true)}"),
]:
    assert a in s, a[:60]
    s = s.replace(a, b)


for a, b in [
    ('\n  <p class="note noprint">Protótipo com dados fictícios guardados localmente no browser. <a href="javascript:resetDemo()">Repor dados de demonstração</a>.</p>', ''),
    ("anos: ()=>['2024','2025','2026'].map(y=>[y,y])", "anos: ()=>ANOS_CT().map(y=>[y,y])"),
    ("AF.anos.length ? [...AF.anos].sort() : ['2024','2025','2026']", "AF.anos.length ? [...AF.anos].sort() : ANOS_CT()"),
    ("BaseGov geral (3 anos)", "Procedimentos INCM"),
    ("BaseGov (geral, 3 anos)", "Procedimentos com a INCM"),
    ("(INCM + BaseGov, 3 anos)", "(INCM, 2012-2026)"),
    ("(BaseGov + INCM, 3 anos)", "(INCM, 2012-2026)"),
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
s = s.replace("<title>Preventive Report</title>", '<title>Preventive Report</title>\n<link rel="manifest" href="manifest.webmanifest">\n<meta name="theme-color" content="#00338D">\n<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Preventive Report">', 1)
CABECA = CABECA_BASE.replace("</script>", "window.INCM_LOGO_PDF = '" + json.load(open(os.path.join(AQUI, 'kon-pecas.json'), encoding='utf-8'))['incm_logo_escuro'] + "';\n</script>", 1)
i = s.find("<script"); s = s[:i] + CABECA + s[i:]
j = s.rfind("</body>"); s = s[:j] + BLOCO + s[j:]
import sys; sys.path.insert(0, AQUI); import layout_kon; s = layout_kon.aplicar(s)
import home_kon; s = home_kon.aplicar(s)
import rede_kon; s = rede_kon.aplicar(s)
# sem travessões em lado nenhum da página: passam a hífen
for _a, _b in ((" \u2014 ", " - "), ("\u2014", "-"), (" \u2013 ", " - "), ("\u2013", "-")):
    s = s.replace(_a, _b)
open(SAIDA, "w", encoding="utf-8").write(s)
print("gerado", SAIDA, len(s), "| ' · ' restantes:", s.count(" · "))

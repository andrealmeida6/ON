"""Cabeçalho e rodapé do KPMG On para o Preventive Report.

Origem: Mockup-KPMGOn-Home-Atual.html e Mockup-Companies-Atual (para partilhar).html
(tokens e header de kon-global.css, painel de notificações nv2, rodapé KPMG).
As peças extraídas estão em kon-pecas.json. Mantém os ganchos de que o portal precisa:
#nav com botões data-r (classe "on" na secção ativa), #uname, .user/.avatar, classes hdr/nav (vista mobile).
"""
import json, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "kon-pecas.json"), encoding="utf-8"))

NAV = [("pedidos", "Pedidos"), ("analises", "Análises"), ("fornecedores", "Fornecedores"), ("metodologia", "Rotinas")]

CABECALHO = """<header class="konh hdr" id="konHeader" role="banner">
  <a class="konh-skip" href="#app">Saltar para o conteúdo</a>
  <div class="konh-row">
    <div class="konh-brand"><a onclick="go('#/pedidos')" aria-label="Preventive Report"><img src="{logo}" alt="KPMG"><span class="konh-app">Preventive Report</span></a></div>
    <nav class="konh-nav nav" id="nav" aria-label="Navegação principal">
      {nav}
    </nav>
    <div class="konh-acts ps-h-acts">
      <div class="konh-pill">
        <span class="konh-meteo" id="konhMeteo" title="Lisboa, IPMA" hidden><span class="konh-meteo-ico" aria-hidden="true">{meteo}</span><span class="konh-meteo-t"><span class="min" id="konhMin">--</span><span class="sep">/</span><span class="max" id="konhMax">--</span></span></span>
        <span class="konh-pill-sep" id="konhSep" aria-hidden="true" hidden></span>
        <span class="konh-hora" id="konhHora">--:--</span>
      </div>
      <button type="button" class="konh-lang" title="português (Portugal)">pt</button>
      <div id="nv2-root" class="nv2-wrap">
        <button type="button" class="nv2-trigger" id="nv2Btn" aria-label="Notificações" aria-haspopup="true" aria-expanded="false">{sino}<span class="nv2-badge" id="nv2Badge" aria-hidden="true"></span></button>
        <div class="nv2-panel" id="nv2Panel" role="dialog" aria-label="Notificações">
          <div class="nv2-panel-header"><div class="nv2-panel-title">{sino}Notificações</div>
            <div class="nv2-panel-actions"><button type="button" class="nv2-textbtn" id="nv2Lidas">Marcar como lidas</button></div></div>
          <ul class="nv2-list" id="nv2Lista" aria-live="polite"></ul>
        </div>
      </div>
      <div class="konh-sub user" id="konhPerfil">
        <button type="button" class="konh-avatar avatar" id="konhPerfilBtn" aria-haspopup="true" aria-expanded="false" aria-controls="konhPainel" title="">--</button>
        <div class="konh-painel" id="konhPainel" role="menu">
          <div class="konh-idcard"><span class="konh-avatar" aria-hidden="true">--</span><span class="konh-idtext"><b id="uname">Utilizador</b><span id="ulogin"></span></span></div>
          <div class="konh-painel-sec konh-painel-fim"><a role="menuitem" class="konh-item danger" id="konhSair" href="#"><span class="ico" aria-hidden="true">{sair}</span><span>Sair</span></a></div>
        </div>
      </div>
    </div>
  </div>
</header>"""

RODAPE = """<footer id="footer" role="contentinfo" class="footer kon-footer">
  <div class="footer-bottom">
    <div class="kon-footer-in">
      <div class="kon-footer-links"><button type="button">Legal</button><button type="button">Privacy</button><button type="button">Contact us</button></div>
      <p>© 2026&nbsp;KPMG &amp; Associados – Sociedade de Revisores Oficiais de Contas, S.A., sociedade anónima portuguesa e membro da rede global KPMG, composta por firmas membro independentes associadas com a KPMG International Limited, uma sociedade inglesa de responsabilidade limitada por garantia. Todos os direitos reservados.</p>
      <p>© 2026&nbsp;KPMG Advisory – Consultores de Gestão, S.A., sociedade anónima portuguesa e membro da rede global KPMG, composta por firmas membro independentes associadas com a KPMG International Limited, uma sociedade inglesa de responsabilidade limitada por garantia. Todos os direitos reservados.</p>
      <p>Para mais informação relativamente à estrutura da organização global da KPMG por favor consulte: <a href="https://kpmg.com/governance" target="_blank" rel="noopener">https://kpmg.com/governance</a>.</p>
    </div>
  </div>
</footer>"""

CSS_EXTRA = """
/* ---- Preventive Report: integração do header/footer KPMG On com o portal ---- */
.konh{position:sticky;top:0;z-index:50;background:#fff;border-bottom:1px solid var(--kon-gray-200);box-shadow:0 4px 14px rgba(15,23,42,.04);font-family:var(--font,var(--kon-font))}
.konh .konh-brand>a{cursor:pointer}
.konh .konh-app{color:var(--kon-blue);font-size:15px}
.konh .konh-nav.nav{margin-left:8px;flex:1;gap:2px}
.konh .konh-nav button.konh-link{all:unset;box-sizing:border-box;cursor:pointer;padding:9px 14px;border-radius:999px;font-size:13.5px;font-weight:700;color:var(--kon-gray-500);white-space:nowrap;display:inline-flex;align-items:center;gap:7px;line-height:1.2;transition:background .15s,color .15s}
.konh .konh-nav button.konh-link:hover{background:var(--kon-gray-100);color:var(--kon-blue)}
.konh .konh-nav button.konh-link.on{background:var(--kon-blue-50);color:var(--kon-blue)}
.konh .konh-nav button.konh-link:focus-visible{outline:2px solid var(--kon-blue-light);outline-offset:2px}
.konh .konh-nav button.konh-link svg{display:none}
.konh .konh-sub.user{border:0;background:none;padding:0;gap:0}
.konh .konh-toggle{display:none!important}
.konh .ps-h-acts .btn.ghost.sm{border-radius:999px}
.nv2-card{cursor:default}
footer.kon-footer{border-top:0;background:none;position:relative;z-index:1;margin-top:40px}
footer.kon-footer .footer-bottom{background-color:rgb(12,35,60);color:#fff;font-size:14px;padding:40px 20px 28px}
footer.kon-footer .kon-footer-in{max-width:1400px;margin:0 auto;padding:0 4px}
footer.kon-footer .kon-footer-links{display:flex;flex-wrap:wrap;gap:20px;margin-bottom:18px}
footer.kon-footer .kon-footer-links button{all:unset;cursor:pointer;color:#fff;font-size:14px;border-bottom:1px solid #fff;line-height:1.5}
footer.kon-footer p{margin:0 0 10px;color:#fff;font-size:14px;line-height:1.5;text-align:left}
footer.kon-footer a{color:#fff;text-decoration:underline}
@media screen and (max-width:760px){
  .konh .konh-pill,.konh .konh-lang{display:none}
  .konh .konh-app{display:none}
  footer.kon-footer .footer-bottom{padding-bottom:96px}
}
body.mob .konh .konh-pill,body.mob .konh .konh-lang,body.mob .konh .konh-app{display:none}
/* ecrã estreito: a navegação passa a linha própria por baixo da marca e das ações */
@media screen and (max-width:760px){
  .konh .konh-row{flex-wrap:wrap;gap:10px;padding:8px 14px 0;min-height:0}
  .konh .konh-acts{margin-left:auto}
  .konh .konh-nav.nav{position:static!important;transform:none!important;width:auto!important;left:auto!important;right:auto!important;bottom:auto!important;
    order:3;flex:1 0 100%;margin:0 -14px;padding:6px 8px;justify-content:space-around;background:#fff;border-top:1px solid var(--kon-gray-200);backdrop-filter:none}
  .konh .konh-nav button.konh-link{padding:8px 10px;font-size:13px}
}
body.mob .konh .konh-row{flex-wrap:wrap;gap:10px;padding:8px 14px 0;min-height:0}
body.mob .konh .konh-acts{margin-left:auto}
body.mob .konh .konh-nav.nav{position:static!important;transform:none!important;width:auto!important;left:auto!important;right:auto!important;bottom:auto!important;
  order:3;flex:1 0 100%;margin:0 -14px;padding:6px 8px;justify-content:space-around;background:#fff;border-top:1px solid var(--kon-gray-200);backdrop-filter:none}
body.mob .konh .konh-nav button.konh-link{padding:8px 10px;font-size:13px}
body.mob footer.kon-footer .footer-bottom{padding-bottom:96px}
"""

JS = r"""
<script>
/* Header KPMG On: hora, meteorologia (IPMA, Lisboa), menu do avatar e notificações (comentários dos pedidos) */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var hora = function () { var d = new Date(); $('konhHora').textContent = String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); };
  hora(); setInterval(hora, 20000);
  var mostrarMeteo = function (min, max, fonte) {
    if (!isFinite(min) || !isFinite(max)) return false;
    $('konhMin').textContent = Math.round(min) + '°'; $('konhMax').textContent = Math.round(max) + '°';
    $('konhMeteo').title = 'Lisboa, ' + fonte; $('konhMeteo').hidden = false; $('konhSep').hidden = false; return true;
  };
  var comTempo = function (url, ms) {
    var c = new AbortController(), t = setTimeout(function () { c.abort(); }, ms);
    return fetch(url, { signal: c.signal }).then(function (r) { clearTimeout(t); if (!r.ok) throw new Error(r.status); return r.json(); });
  };
  comTempo('https://api.ipma.pt/open-data/forecast/meteorology/cities/daily/1110600.json', 4000).then(function (j) {
    var d = j && j.data && j.data[0]; if (!d || !mostrarMeteo(+d.tMin, +d.tMax, 'IPMA')) throw new Error('sem dados');
  }).catch(function () {
    return comTempo('https://api.open-meteo.com/v1/forecast?latitude=38.72&longitude=-9.14&daily=temperature_2m_min,temperature_2m_max&timezone=Europe%2FLisbon&forecast_days=1', 6000).then(function (j) {
      var d = j && j.daily; if (d) mostrarMeteo(+d.temperature_2m_min[0], +d.temperature_2m_max[0], 'Open-Meteo');
    });
  }).catch(function () {});

  var perfil = $('konhPerfil'), pbtn = $('konhPerfilBtn');
  pbtn.addEventListener('click', function (e) { e.stopPropagation(); var a = !perfil.classList.contains('open'); perfil.classList.toggle('open', a); pbtn.setAttribute('aria-expanded', a); fecharNv(); });

  var painel = $('nv2Panel'), nbtn = $('nv2Btn'), lista = $('nv2Lista'), badge = $('nv2Badge');
  var CHAVE_LIDAS = 'incm_nv2_lidas';
  var lidas = function () { return localStorage.getItem(CHAVE_LIDAS) || ''; };
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var itens = function () {
    var c = (typeof CHAT === 'object' && CHAT) ? CHAT : {}, out = [];
    Object.keys(c).forEach(function (th) { (c[th] || []).forEach(function (m) { if (m && m.ts) out.push({ th: th, m: m }); }); });
    out.sort(function (a, b) { return a.m.ts < b.m.ts ? 1 : -1; });
    return out.slice(0, 15);
  };
  var desenhar = function () {
    var it = itens(), ult = lidas();
    var novos = it.filter(function (x) { return x.m.ts > ult; }).length;
    badge.textContent = novos ? String(novos) : ''; badge.style.display = novos ? '' : 'none';
    lista.innerHTML = it.length ? it.map(function (x) {
      var d = x.m.ts.slice(0, 10).split('-').reverse().join('/') + ' ' + x.m.ts.slice(11, 16);
      return '<li class="nv2-card nv2-t-comment' + (x.m.ts > ult ? ' nv2-unread' : '') + '"><div class="nv2-body"><div class="nv2-text"><b>' + esc(x.th) + '</b> ' + esc(x.m.name || '') + ': ' + esc(x.m.text || '') + '</div><div class="nv2-time">' + d + '</div></div></li>';
    }).join('') : '<li class="nv2-empty"><div class="nv2-empty-title">Sem notificações</div><div class="nv2-empty-sub">Os comentários dos pedidos aparecem aqui.</div></li>';
  };
  var fecharNv = function () { painel.classList.remove('nv2-open'); nbtn.setAttribute('aria-expanded', 'false'); };
  nbtn.addEventListener('click', function (e) { e.stopPropagation(); desenhar(); var a = !painel.classList.contains('nv2-open'); painel.classList.toggle('nv2-open', a); nbtn.setAttribute('aria-expanded', a); perfil.classList.remove('open'); });
  painel.addEventListener('click', function (e) { e.stopPropagation(); });
  $('nv2Lidas').addEventListener('click', function () { var it = itens(); if (it.length) localStorage.setItem(CHAVE_LIDAS, it[0].m.ts); desenhar(); });
  document.addEventListener('click', function () { perfil.classList.remove('open'); pbtn.setAttribute('aria-expanded', 'false'); fecharNv(); });
  window.konhAtualizar = desenhar;
  setInterval(desenhar, 15000);
})();
</script>
"""


def aplicar(s):
    nav = "\n      ".join(f'<button class="konh-link" data-r="{r}" onclick="go(\'#/{r}\')">{t}</button>' for r, t in NAV)
    cab = CABECALHO.format(logo=P["logo"], nav=nav, meteo=P["meteo"], sino=P["sino"], sair=P["sair"])
    s, n1 = re.subn(r'(?s)<header class="hdr ps-h">.*?</header>', lambda m: cab, s, count=1)
    s, n2 = re.subn(r'(?s)<footer><div class="in">.*?</div></footer>', lambda m: RODAPE, s, count=1)
    assert n1 == 1 and n2 == 1, (n1, n2)
    css = "<style>\n/* KPMG On: tokens + header (kon-global.css) */\n" + P["css_kon"] + "\n/* KPMG On: notificações (nv2) */\n" + P["css_nv2"] + CSS_EXTRA + "</style>\n"
    i = s.find("</head>"); s = s[:i] + css + s[i:]
    j = s.rfind("</body>"); s = s[:j] + JS + s[j:]
    return s

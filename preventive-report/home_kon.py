"""Home do KPMG On (Mockup-KPMGOn-Home-Atual.html) e página da empresa INCM para o Preventive Report.

- #/inicio: destaque KPMG On com saudação e indicadores dos pedidos (Supabase), acesso rápido às
  empresas (só a INCM, com o logótipo), acesso rápido ao serviço Preventive Report e "Depende de mim"
  (pedidos que aguardam aprovação ou foram devolvidos).
- #/empresa/incm: ficha da empresa (dados do Portal BASE carregados do Supabase) e serviços: Preventive Report.
- O serviço entra na aplicação (#/pedidos). Depois da entrada, a página abre na Home.
"""
import json, os

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "kon-pecas.json"), encoding="utf-8"))

CSS_EXTRA = """
/* ---- Home KPMG On dentro do portal ---- */
body{overflow-x:hidden}
#app .kon-home{margin:-28px calc(50% - 50vw) 0;font-family:var(--font,var(--kon-font))}
/* desktop: faixa de teste e cabeçalho fixos no topo; na Home o cabeçalho fica por cima do destaque (transparente até ao scroll) */
@media screen and (min-width:761px){
  body:not(.mob) .demo-flag{position:fixed;top:0;left:0;right:0;z-index:70}
  body:not(.mob) .konh{position:fixed!important;top:29px;left:0;right:0;z-index:60}
  body:not(.mob){padding-top:100px}
  body:not(.mob):has(.kon-home){padding-top:29px}
  body:not(.mob):has(.kon-home) #app{padding-top:0}
  body:not(.mob):has(.kon-home) #app .kon-home{margin-top:0}
}
#app .kon-home .kon-hero{border-radius:0}
.kon-home .kon-co{cursor:pointer}
.kon-home .kon-co-logo{display:grid;place-items:center;padding:10px;background:linear-gradient(135deg,#0C233C,#00338D)}
.kon-home .kon-co-logo img{max-width:100%;max-height:100%;object-fit:contain;display:block}
.kon-home .kon-ft{cursor:pointer}
.kon-emp{max-width:1400px;margin:0 auto;padding:8px 0 40px;font-family:var(--font,var(--kon-font))}
.kon-emp-top{display:flex;align-items:center;gap:22px;background:#fff;border:1px solid var(--kon-gray-200);border-radius:var(--kon-r);box-shadow:var(--kon-sh-sm);padding:22px 24px;margin-bottom:22px}
.kon-emp-logo{width:150px;height:64px;border-radius:14px;background:linear-gradient(135deg,#0C233C,#00338D);display:grid;place-items:center;padding:12px;flex:none}
.kon-emp-logo img{max-width:100%;max-height:100%;object-fit:contain}
.kon-emp-top h1{margin:0;font-size:24px;color:var(--kon-blue);line-height:1.2}
.kon-emp-top p{margin:4px 0 0;color:var(--kon-gray-500);font-size:14px}
.kon-emp-kpis{display:flex;gap:28px;margin-left:auto;flex-wrap:wrap}
.kon-emp-kpis div{text-align:right}
.kon-emp-kpis b{display:block;font-size:20px;color:var(--kon-gray-900)}
.kon-emp-kpis span{font-size:12px;color:var(--kon-gray-500)}
.kon-emp h2{font-size:18px;color:var(--kon-gray-900);margin:6px 0 12px}
.kon-svcs{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.kon-svc{all:unset;box-sizing:border-box;cursor:pointer;display:flex;gap:16px;align-items:flex-start;background:#fff;border:1px solid var(--kon-gray-200);border-radius:var(--kon-r);padding:20px;box-shadow:var(--kon-sh-sm);transition:box-shadow .15s,transform .15s,border-color .15s}
.kon-svc:hover{border-color:var(--kon-blue-light);box-shadow:var(--kon-sh-md);transform:translateY(-2px)}
.kon-svc-ico{width:48px;height:48px;border-radius:14px;background:var(--kon-blue-50);color:var(--kon-blue);display:grid;place-items:center;flex:none}
.kon-svc-ico svg{width:22px;height:22px}
.kon-svc b{display:block;font-size:16px;color:var(--kon-gray-900)}
.kon-svc span{display:block;font-size:13.5px;color:var(--kon-gray-500);margin-top:4px;line-height:1.45}
.kon-svc em{display:inline-block;font-style:normal;margin-top:12px;font-size:13px;font-weight:700;color:var(--kon-blue)}
@media screen and (max-width:760px){#app .kon-home{margin:-28px -16px 0}.kon-emp-top{flex-wrap:wrap}.kon-emp-kpis{margin-left:0}}
"""

JS = r"""
<script>
/* Home do KPMG On e página da empresa INCM (rotas #/inicio e #/empresa/incm) */
(function () {
  'use strict';
  var LOGO_KPMG = '__LOGO_BRANCO__', LOGO_INCM = '__INCM__', HERO = '__HERO__';
  var ICO_APP = '__ICO_APP__', ICO_ROW = '__ICO_ROW__', ICO_CARD = '__ICO_CARD__';
  var esc = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var lista = function () { return (typeof PEDIDOS !== 'undefined' && Array.isArray(PEDIDOS)) ? PEDIDOS : []; };
  var conta = function (e) { return lista().filter(function (p) { return p.estado === e; }).length; };
  var marcar = function () { document.querySelectorAll('#nav button').forEach(function (b) { b.classList.toggle('on', b.dataset.r === 'inicio'); }); };
  var dataHoje = function () { return new Date().toLocaleDateString('pt-PT', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }); };
  var saud = function () { var h = new Date().getHours(); return h < 12 ? 'Bom dia' : h < 20 ? 'Boa tarde' : 'Boa noite'; };
  var EST = { prep: 'Em preparação', sub: 'Submetido', cur: 'Aguarda aprovação', dev: 'Devolvido', done: 'Concluído' };

  var home = function () {
    var nome = (window.INCM_USER || '').split(/\s+/)[0] || '';
    var cur = conta('cur'), dev = conta('dev'), sub = conta('sub'), prep = conta('prep');
    var dep = lista().filter(function (p) { return p.estado === 'cur' || p.estado === 'dev'; });
    var linhas = dep.length ? dep.map(function (p) {
      var dt = p.data ? p.data.split('-').reverse().join('/') : '';
      return '<li><a class="kon-row" href="#/pedido/' + encodeURIComponent(p.id) + '"><span class="kon-row-ico">' + ICO_ROW + '</span>' +
        '<span class="kon-row-txt"><b>' + esc(p.objeto || p.id) + '</b><span>INCM - Preventive Report - ' + esc(p.id) + '</span></span>' +
        '<span class="kon-chip">' + esc(EST[p.estado] || '') + (dt ? ' ' + dt : '') + '</span><span class="kon-row-cta">Abrir</span></a></li>';
    }).join('') : '<li class="kon-vazio">Sem pedidos a aguardar aprovação ou devolvidos.</li>';
    app().innerHTML =
      '<div class="kon-home"><section class="kon-hero">' + HERO + '<div class="kon-hero-in"><div>' +
        '<h1 class="kon-hero-lock"><img src="' + LOGO_KPMG + '" alt="KPMG"><span>On</span></h1>' +
        '<div class="kon-hero-ola"><small>' + esc(dataHoje()) + '</small>' + saud() + (nome ? ', ' + esc(nome) : '') + '</div></div>' +
        '<div class="kon-glass">' +
          '<a class="kon-gk destaque" href="#/pedidos" style="--glow:rgba(255,255,255,.35);--dot:#fff"><div><div class="kon-gk-l"><i></i>Aguardam aprovação</div><div class="kon-gk-v">' + cur + '</div><div class="kon-gk-s">pedidos de análise</div></div><span class="kon-gk-cta">Rever agora →</span></a>' +
          '<a class="kon-gk" href="#/pedidos"><div class="kon-gk-l"><i></i>Submetidos</div><div class="kon-gk-v">' + sub + '</div><div class="kon-gk-s">a aguardar execução</div></a>' +
          '<a class="kon-gk" href="#/pedidos" style="--glow:rgba(239,68,68,.45);--dot:#FF8A8A"><div class="kon-gk-l"><i></i>Devolvidos</div><div class="kon-gk-v">' + dev + '</div><div class="kon-gk-s">com pedido de revisão</div></a>' +
          '<a class="kon-gk largo" href="#/pedidos" style="--glow:rgba(245,158,11,.4);--dot:#FFC861"><div class="kon-gk-l"><i></i>Em preparação</div><div class="kon-gk-v">' + prep + '</div><div class="kon-gk-s">rascunhos</div></a>' +
        '</div></div></section>' +
        '<div class="kon-wrap"><section class="kon-dock">' +
          '<div class="kon-dock-head"><h2>Acesso rápido às empresas<span>1</span></h2></div>' +
          '<div class="kon-cos"><a class="kon-co" href="#/empresa/incm"><div class="kon-co-logo"><img src="' + LOGO_INCM + '" alt="INCM"></div>' +
            '<div><b title="Imprensa Nacional-Casa da Moeda">INCM</b><div class="kon-co-meta"><span>1 serviço</span></div></div></a></div>' +
          '<div class="kon-fx"><div class="kon-dock-head"><h2>Acessos rápidos<span>1</span></h2></div>' +
            '<div class="kon-fts"><a class="kon-ft kon-ft--app" href="#/pedidos"><span class="kon-ft-ico" aria-hidden="true">' + ICO_APP + '</span>' +
            '<span class="kon-ft-txt"><b>Preventive Report</b><span>INCM</span></span></a></div></div>' +
        '</section>' +
        '<section class="kon-grid"><div class="kon-card"><div class="kon-card-head"><h3><span class="ic">' + ICO_CARD + '</span>Depende de mim</h3></div>' +
          '<ul class="kon-list">' + linhas + '</ul></div></section></div></div>';
  };

  var empresa = function () {
    var n = (typeof CT !== 'undefined') ? CT.length : 0;
    var v = (typeof CT !== 'undefined') ? CT.reduce(function (a, c) { return a + (+c.valor || 0); }, 0) : 0;
    var anos = (typeof ANOS_CT === 'function') ? ANOS_CT() : [];
    app().innerHTML = '<div class="kon-emp">' +
      '<div class="kon-emp-top"><div class="kon-emp-logo"><img src="' + LOGO_INCM + '" alt="INCM"></div>' +
        '<div><h1>Imprensa Nacional-Casa da Moeda, S.A.</h1><p>NIF 500792887</p></div>' +
        '<div class="kon-emp-kpis"><div><b>' + n.toLocaleString('pt-PT') + '</b><span>contratos no Portal BASE' + (anos.length ? ' (' + anos[0] + '-' + anos[anos.length - 1] + ')' : '') + '</span></div>' +
        '<div><b>' + (typeof keur === 'function' ? keur(v) : v.toLocaleString('pt-PT') + ' €') + '</b><span>valor contratual</span></div>' +
        '<div><b>' + lista().length.toLocaleString('pt-PT') + '</b><span>pedidos de análise</span></div></div></div>' +
      '<h2>Serviços</h2><div class="kon-svcs">' +
        '<a class="kon-svc" href="#/pedidos"><span class="kon-svc-ico">' + ICO_APP + '</span><span><b>Preventive Report</b>' +
        '<span>Análise preventiva dos procedimentos de contratação: fornecedores, concorrência e rotinas de controlo.</span><em>Entrar →</em></span></a>' +
      '</div></div>';
  };

  var meu = function () {
    var h = location.hash || '';
    if (h === '' || h === '#' || h === '#/' || h.indexOf('#/inicio') === 0) { marcar(); window.scrollTo(0, 0); home(); return true; }
    if (h.indexOf('#/empresa') === 0) { marcar(); window.scrollTo(0, 0); empresa(); return true; }
    return false;
  };
  var orig = route;
  route = function () { if (!meu()) orig(); };
  window.addEventListener('hashchange', meu);
  /* cabeçalho sólido ao fazer scroll (como no kon-header.js) */
  var hdr = document.getElementById('konHeader');
  var solida = function () { if (hdr) hdr.classList.toggle('solida', window.scrollY > 10); };
  window.addEventListener('scroll', solida, { passive: true }); solida();
})();
</script>
"""


def aplicar(s):
    js = (JS.replace("__LOGO_BRANCO__", P["logo_branco"]).replace("__INCM__", P["incm_logo"])
            .replace("__HERO__", P["hero_svg"].replace("'", "\\'").replace("\n", " "))
            .replace("__ICO_APP__", P["ico_app"].replace("'", "\\'").replace("\n", " "))
            .replace("__ICO_ROW__", P["ico_row"].replace("'", "\\'").replace("\n", " "))
            .replace("__ICO_CARD__", P["ico_card"].replace("'", "\\'").replace("\n", " ")))
    css = "<style>\n/* KPMG On: Home (kon-global.css, secção 4) */\n" + P["css_home"] + "\n" + P["css_ft"] + CSS_EXTRA + "</style>\n"
    i = s.find("</head>"); s = s[:i] + css + s[i:]
    j = s.rfind("</body>"); s = s[:j] + js + s[j:]
    return s

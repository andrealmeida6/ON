"""Preventive Report: rede de entidades relacionadas (Análises), resumo do resultado na lista de pedidos
e barra das rotinas abaixo do cabeçalho fixo. Aplicado por construir_pagina.py.

Rede: grafo de forças (D3 v7, carregado do CDN só quando é preciso), um grupo de cada vez com a lista
de grupos ao lado, zoom, arrastar, destaque das ligações ao passar o cursor e pesquisa. Segue as práticas
habituais dos grafos de propriedade (Open Ownership, yFiles): empresas e pessoas com formas e cores
distintas, sócio e gerência com traços distintos, percentagem de capital na ligação.
"""

CSS = r"""<style>
/* ---------- barra das rotinas: fica por baixo do cabeçalho fixo ---------- */
body .rnav:not(.pnav){top:var(--topo-fixo,100px)!important;z-index:45}

/* ---------- resultado na lista de pedidos ---------- */
.rsum{display:inline-flex;flex-direction:column;gap:6px;min-width:150px;cursor:help}
.rsum-bar{display:flex;gap:2px}
.rsum-bar i{flex:1;height:6px;border-radius:3px;background:#E2E8F0}
.rsum-bar i.ok{background:var(--st-ok)}.rsum-bar i.y{background:var(--st-y-fill)}.rsum-bar i.o{background:var(--st-o-fill)}
.rsum-bar i.inf{background:#7fb2e5}.rsum-bar i.int{background:#fff;box-shadow:inset 0 0 0 1px #cbd5e1}
.rsum-txt{display:flex;gap:10px;font-size:12px;font-weight:600;color:#475569;white-space:nowrap}
.rsum-txt span{display:inline-flex;align-items:center;gap:5px}
.rsum-txt span::before{content:'';width:8px;height:8px;border-radius:50%;background:currentColor}
.rsum-txt .o{color:#C2410C}.rsum-txt .y{color:#A16207}.rsum-txt .ok{color:var(--st-ok)}
.rsum-txt b{font-weight:800}

/* ---------- rede de entidades relacionadas ---------- */
.rede{display:grid;grid-template-columns:270px 1fr;gap:16px;min-height:600px}
.rede-lado{display:flex;flex-direction:column;gap:8px;min-width:0}
.rede-lado input{width:100%;box-sizing:border-box;border:1px solid var(--line,#E2E8F0);border-radius:10px;padding:8px 11px;font:inherit;font-size:13px}
.rede-lista{flex:1;overflow:auto;max-height:640px;display:flex;flex-direction:column;gap:4px;padding-right:2px}
.rede-lista button{all:unset;box-sizing:border-box;display:block;width:100%;padding:9px 11px;border-radius:10px;border:1px solid transparent;cursor:pointer}
.rede-lista button:hover{background:var(--primary-50,#EEF4FF)}
.rede-lista button.on{background:var(--primary-50,#EEF4FF);border-color:#00338D}
.rede-lista b{display:flex;justify-content:space-between;font-size:13px;color:#0C233C}
.rede-lista b small{font-weight:600;color:#64748B;font-size:11px}
.rede-lista em{display:block;font-style:normal;font-size:11.5px;color:#64748B;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rede-main{min-width:0;display:flex;flex-direction:column;gap:10px}
.rede-barra{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.rede-tit b{font-size:14px;color:#0C233C}.rede-tit span{font-size:12px;color:#64748B;margin-left:8px}
.rede-ctl{display:flex;gap:6px}
.rede-ctl button{border:1px solid var(--line,#E2E8F0);background:#fff;border-radius:8px;padding:5px 10px;font:inherit;font-size:12px;font-weight:600;cursor:pointer;color:#2B3E57}
.rede-ctl button:hover{border-color:#00338D;color:#00338D}
.rede-ctl button.on{background:#00338D;color:#fff;border-color:#00338D}
.rede-tela{position:relative;border:1px solid var(--line,#E2E8F0);border-radius:14px;background:radial-gradient(circle at 1px 1px,#E2E8F0 1px,transparent 0) 0 0/22px 22px,#FBFCFE;overflow:hidden}
.rede-svg{display:block;width:100%;height:620px;cursor:grab;touch-action:none}
.rede-svg:active{cursor:grabbing}
.rede-svg .l{stroke:#94A3B8;stroke-opacity:.75;fill:none;transition:stroke-opacity .15s}
.rede-svg .l.ger{stroke-dasharray:5 4}
.rede-svg .n{cursor:pointer;transition:opacity .15s}
.rede-svg .n text{font-size:11px;font-weight:600;fill:#1E293B;paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round;pointer-events:none}
.rede-svg .n.p text{font-size:10px;font-weight:500;fill:#475569}
.rede-svg.sem-rot-p .n.p text{display:none}
.rede-svg.sem-rot-e .n.e text{display:none}
.rede-svg.foco .n:not(.viz){opacity:.12}
.rede-svg.foco .l:not(.viz){stroke-opacity:.06}
.rede-svg.foco .l.viz{stroke:#F68D2E;stroke-opacity:1}
.rede-svg.foco .n.viz text{display:block!important}
.rede-svg .n.achado circle,.rede-svg .n.achado rect{stroke:#F68D2E!important;stroke-width:4px!important}
.rede-leg{display:flex;flex-wrap:wrap;gap:14px;font-size:12px;color:#475569;align-items:center}
.rede-leg span{display:inline-flex;align-items:center;gap:6px}
.rede-leg svg{width:22px;height:14px}
.rede-det .tbl-wrap{max-height:280px;overflow:auto}
.rede-det td small{color:#64748B}
@media (max-width:900px){.rede{grid-template-columns:1fr}.rede-lista{flex-direction:row;overflow-x:auto;max-height:none}.rede-lista button{min-width:200px}.rede-svg{height:440px}}
</style>
"""

JS = r"""<script>
(function () {
  /* ---------- barra das rotinas abaixo do cabeçalho (o cabeçalho também é fixo) ---------- */
  var topo = function () {
    var h = document.getElementById('konHeader'); if (!h) return;
    var b = Math.max(0, Math.round(h.getBoundingClientRect().bottom));
    document.documentElement.style.setProperty('--topo-fixo', (b || 70) + 'px');
  };
  window.addEventListener('scroll', topo, { passive: true }); window.addEventListener('resize', topo);
  window.addEventListener('hashchange', function () { setTimeout(topo, 50); }); setTimeout(topo, 300);

  /* ---------- resumo do resultado na lista de pedidos ---------- */
  window.resumoResultado = function (r) {
    var st = r.st || {}, tip = ROT_ORDER.map(function (k) { return 'Rotina ' + ROT[k].n + ' - ' + ROT[k].t + ': ' + (STL[st[k]] || 'Não aplicável'); }).join('<br>');
    var barra = ROT_ORDER.map(function (k) { return '<i class="' + (st[k] || 'na') + '"></i>'; }).join('');
    var txt = (r.nO ? '<span class="o"><b>' + r.nO + '</b> prioritário' + (r.nO > 1 ? 's' : '') + '</span>' : '') +
              (r.nY ? '<span class="y"><b>' + r.nY + '</b> a analisar</span>' : '') +
              (!r.nO && !r.nY ? '<span class="ok">Sem alertas</span>' : '');
    return '<div class="rsum" data-tip="' + esc(tip) + '"><div class="rsum-bar">' + barra + '</div><div class="rsum-txt">' + txt + '</div></div>';
  };

  /* ---------- rede de entidades relacionadas ---------- */
  var D3 = 'https://cdn.jsdelivr.net/npm/d3@7.9.0/dist/d3.min.js', d3p = null;
  var carregarD3 = function () {
    if (window.d3) return Promise.resolve();
    if (!d3p) d3p = new Promise(function (ok, ko) { var s = document.createElement('script'); s.src = D3; s.onload = ok; s.onerror = function () { d3p = null; ko(); }; document.head.appendChild(s); });
    return d3p;
  };
  var COR = { adj: '#00338D', conv: '#0091DA', pes: '#F68D2E', soc: '#7213EA' };
  var eCo = function (n) { return /\b(S\.?A\.?|SGPS|LDA|Lda|B\.V\.|S\.L\.|LIMITED|LTD|GMBH|INC|PLC|SOCIEDADE|UNIPESSOAL|HOLDING|S\.R\.L\.)\b/i.test(n); };
  var sa = function (x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); };
  var curto = function (t, n) { t = String(t || ''); return t.length > n ? t.slice(0, n - 1) + '…' : t; };

  /* nós e ligações de um conjunto de entidades: só pessoas/entidades comuns a 2 ou mais */
  function grafo(ids) {
    var lig = {}, papel = {};
    ids.forEach(function (id) {
      var s = SUPM[id]; if (!s) return;
      (s.socios || []).forEach(function (x) { var p = x.split('|'), n = p[0].trim(); if (!n) return; (lig[n] = lig[n] || {})[id] = 1; (papel[n + '\u0001' + id] = papel[n + '\u0001' + id] || {}).soc = p[1] || 'sócio'; });
      (s.gestao || []).forEach(function (n) { n = String(n).trim(); if (!n) return; (lig[n] = lig[n] || {})[id] = 1; (papel[n + '\u0001' + id] = papel[n + '\u0001' + id] || {}).ger = 1; });
    });
    var nos = [], links = [], valor = {}, nct = {}, adj = {};
    CT.forEach(function (c) { if (ids.indexOf(c.adj) >= 0) { valor[c.adj] = (valor[c.adj] || 0) + (+c.valor || 0); nct[c.adj] = (nct[c.adj] || 0) + 1; adj[c.adj] = 1; } });
    var vmax = Math.max.apply(null, ids.map(function (i) { return valor[i] || 0; }).concat([1]));
    ids.forEach(function (id) { var s = SUPM[id]; if (!s) return;
      nos.push({ id: id, tipo: 'e', nome: s.nome, adj: !!adj[id], v: valor[id] || 0, n: nct[id] || 0, r: 10 + 14 * Math.sqrt((valor[id] || 0) / vmax) }); });
    Object.keys(lig).forEach(function (n) {
      var es = Object.keys(lig[n]); if (es.length < 2) return;
      var pid = 'p:' + n; nos.push({ id: pid, tipo: 'p', nome: n, co: eCo(n), r: 6, es: es });
      es.forEach(function (id) { var pp = papel[n + '\u0001' + id] || {}; links.push({ source: pid, target: id, soc: pp.soc, ger: pp.ger }); });
    });
    return { nos: nos, links: links };
  }

  window.redeRelacoes = function (ids) {
    var C = relComponents(ids); window.REDE_IDS = ids;
    if (!C.length) return '<div class="muted">Sem entidades relacionadas para os filtros.</div>';
    return '<div class="rede" id="redeRel"><div class="muted">A preparar a rede…</div></div>';
  };
  new MutationObserver(function () { var el = document.getElementById('redeRel'); if (el && !el.dataset.ok) { el.dataset.ok = 1; montar(el, window.REDE_IDS || []); } })
    .observe(document.body, { childList: true, subtree: true });

  function montar(el, ids) {
    var C = relComponents(ids);
    var G = C.map(function (c, i) { var g = grafo(c); return { i: i, ids: c, g: g, comuns: g.nos.filter(function (n) { return n.tipo === 'p'; }).length,
      txt: sa(c.map(function (id) { return SUPM[id].nome + ' ' + SUPM[id].nif; }).join(' ') + ' ' + g.nos.map(function (n) { return n.nome; }).join(' ')) }; });
    el.innerHTML =
      '<div class="rede-lado"><input type="search" placeholder="Procurar entidade, NIF ou pessoa…" aria-label="Procurar na rede">' +
      '<div class="rede-lista">' + G.map(function (g) {
        return '<button data-g="' + g.i + '"><b>Grupo ' + (g.i + 1) + ' <small>' + g.ids.length + ' entidades</small></b><em>' + esc(g.ids.slice(0, 3).map(function (id) { return curto(SUPM[id].nome, 26); }).join(', ')) + '</em></button>'; }).join('') + '</div></div>' +
      '<div class="rede-main"><div class="rede-barra"><div class="rede-tit"></div><div class="rede-ctl">' +
      '<button data-z="in" title="Aproximar">+</button><button data-z="out" title="Afastar">−</button><button data-z="fit">Ajustar</button><button data-z="todos">Todos os grupos</button></div></div>' +
      '<div class="rede-tela"><svg class="rede-svg" role="img" aria-label="Rede de entidades relacionadas"></svg></div>' +
      '<div class="rede-leg">' +
        '<span><svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="6" fill="' + COR.adj + '"/></svg>Adjudicatária da INCM (tamanho = valor adjudicado)</span>' +
        '<span><svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="6" fill="' + COR.conv + '"/></svg>Só convidada</span>' +
        '<span><svg viewBox="0 0 22 14"><circle cx="11" cy="7" r="4" fill="' + COR.pes + '"/></svg>Pessoa em comum</span>' +
        '<span><svg viewBox="0 0 22 14"><rect x="6" y="2" width="10" height="10" rx="2" fill="' + COR.soc + '"/></svg>Entidade sócia em comum</span>' +
        '<span><svg viewBox="0 0 22 14"><line x1="1" y1="7" x2="21" y2="7" stroke="#64748B" stroke-width="2"/></svg>Sócio</span>' +
        '<span><svg viewBox="0 0 22 14"><line x1="1" y1="7" x2="21" y2="7" stroke="#64748B" stroke-width="2" stroke-dasharray="5 4"/></svg>Gerência ou administração</span>' +
      '</div><div class="rede-det"></div></div>';
    var lista = el.querySelector('.rede-lista'), busca = el.querySelector('input'), tit = el.querySelector('.rede-tit'), det = el.querySelector('.rede-det');
    var svgEl = el.querySelector('svg'), atual = null, zoom = null, svg = null, camada = null, achar = '';

    var desenhar = function (sel) {
      atual = sel; var todos = sel === 'todos';
      lista.querySelectorAll('button').forEach(function (b) { b.classList.toggle('on', !todos && +b.dataset.g === sel); });
      el.querySelector('[data-z="todos"]').classList.toggle('on', todos);
      var gs = todos ? G : [G[sel]], nos = [], links = [];
      gs.forEach(function (g) { g.g.nos.forEach(function (n) { nos.push(Object.assign({ grp: g.i }, n)); }); g.g.links.forEach(function (l) { links.push(Object.assign({}, l, { source: l.source, target: l.target })); }); });
      var ents = gs.reduce(function (a, g) { return a + g.ids.length; }, 0), com = gs.reduce(function (a, g) { return a + g.comuns; }, 0);
      tit.innerHTML = '<b>' + (todos ? 'Todos os grupos' : 'Grupo ' + (sel + 1)) + '</b><span>' + ents + ' entidades ligadas por ' + com + ' pessoa(s) ou entidade(s) em comum</span>';
      var W = svgEl.clientWidth || 900, H = svgEl.clientHeight || 560;
      svg = d3.select(svgEl).attr('viewBox', [0, 0, W, H]); svg.selectAll('*').remove();
      camada = svg.append('g');
      /* posições: grupos dispostos em grelha no modo "todos", força dentro de cada grupo */
      var cols = Math.ceil(Math.sqrt(gs.length)), centro = {};
      gs.forEach(function (g, k) { centro[g.i] = todos ? [(k % cols + .5) * (W / cols) * 1.0, (Math.floor(k / cols) + .5) * (W / cols) * .8] : [W / 2, H / 2]; });
      var sim = d3.forceSimulation(nos)
        .force('link', d3.forceLink(links).id(function (d) { return d.id; }).distance(function (l) { return 58 + (l.target.r || 10); }).strength(.7))
        .force('carga', d3.forceManyBody().strength(function (d) { return d.tipo === 'e' ? -340 : -120; }))
        .force('colisao', d3.forceCollide().radius(function (d) { return d.r + (d.tipo === 'e' ? 16 : 6); }))
        .force('x', d3.forceX(function (d) { return centro[d.grp][0]; }).strength(todos ? .25 : .06))
        .force('y', d3.forceY(function (d) { return centro[d.grp][1]; }).strength(todos ? .25 : .06)).stop();
      for (var t = 0; t < 320; t++) sim.tick();
      var ln = camada.append('g').selectAll('line').data(links).join('line')
        .attr('class', function (l) { return 'l' + (l.ger && !l.soc ? ' ger' : ''); })
        .attr('stroke-width', function (l) { var p = parseFloat(String(l.soc || '').replace(',', '.')); return isNaN(p) ? 1.6 : 1.4 + Math.min(p, 100) / 30; })
        .attr('data-tip', function (l) { return ('<b>' + esc(l.source.nome) + '</b><br>' + [l.soc ? 'Sócio' + (/%/.test(l.soc) ? ' (' + l.soc + ')' : '') : '', l.ger ? 'Gerência ou administração' : ''].filter(Boolean).join(' e ') + ' de<br>' + esc(l.target.nome)); });
      var nd = camada.append('g').selectAll('g').data(nos).join('g').attr('class', function (d) { return 'n ' + d.tipo; });
      nd.filter(function (d) { return d.tipo === 'e'; }).append('circle').attr('r', function (d) { return d.r; })
        .attr('fill', function (d) { return d.adj ? COR.adj : COR.conv; }).attr('stroke', '#fff').attr('stroke-width', 2.5);
      nd.filter(function (d) { return d.tipo === 'e'; }).append('text').attr('y', function (d) { return d.r + 13; }).attr('text-anchor', 'middle').text(function (d) { return curto(d.nome, 30); });
      nd.filter(function (d) { return d.tipo === 'p' && !d.co; }).append('circle').attr('r', 6).attr('fill', COR.pes).attr('stroke', '#fff').attr('stroke-width', 2);
      nd.filter(function (d) { return d.tipo === 'p' && d.co; }).append('rect').attr('x', -7).attr('y', -7).attr('width', 14).attr('height', 14).attr('rx', 3).attr('fill', COR.soc).attr('stroke', '#fff').attr('stroke-width', 2);
      nd.filter(function (d) { return d.tipo === 'p'; }).append('text').attr('x', 10).attr('y', 4).text(function (d) { return curto(d.nome, 32); });
      nd.attr('data-tip', function (d) {
        if (d.tipo === 'e') { var s = SUPM[d.id]; return ('<b>' + esc(d.nome) + '</b><br>NIF ' + esc(s.nif || '-') + '<br>' + (d.adj ? d.n + ' contrato(s) com a INCM, ' + eur(d.v) : 'Convidada pela INCM, sem adjudicações') + '<br><i>Clique para abrir a ficha</i>'); }
        return ('<b>' + esc(d.nome) + '</b><br>' + (d.co ? 'Entidade sócia' : 'Pessoa') + ' ligada a ' + d.es.length + ' entidades:<br>' + d.es.map(function (i) { return esc(SUPM[i].nome); }).join('<br>'));
      });
      var pos = function () {
        ln.attr('x1', function (l) { return l.source.x; }).attr('y1', function (l) { return l.source.y; }).attr('x2', function (l) { return l.target.x; }).attr('y2', function (l) { return l.target.y; });
        nd.attr('transform', function (d) { return 'translate(' + d.x + ',' + d.y + ')'; });
      };
      pos(); sim.on('tick', pos);
      /* destaque da vizinhança ao passar o cursor */
      var viz = {}; links.forEach(function (l) { (viz[l.source.id] = viz[l.source.id] || {})[l.target.id] = 1; (viz[l.target.id] = viz[l.target.id] || {})[l.source.id] = 1; });
      nd.on('mouseenter', function (e, d) { svg.classed('foco', true); nd.classed('viz', function (o) { return o.id === d.id || (viz[d.id] || {})[o.id]; }); ln.classed('viz', function (l) { return l.source.id === d.id || l.target.id === d.id; }); })
        .on('mouseleave', function () { svg.classed('foco', false); nd.classed('viz', false); ln.classed('viz', false); })
        .on('click', function (e, d) { if (e.defaultPrevented) return; if (d.tipo === 'e') openFicha(d.id); });
      nd.call(d3.drag()
        .on('start', function (e, d) { if (!e.active) sim.alphaTarget(.25).restart(); d.fx = d.x; d.fy = d.y; })
        .on('drag', function (e, d) { d.fx = e.x; d.fy = e.y; })
        .on('end', function (e, d) { if (!e.active) sim.alphaTarget(0); d.fx = null; d.fy = null; }));
      /* zoom e rótulos conforme a escala */
      var rotulos = function (k) { svg.classed('sem-rot-p', todos ? k < 1.6 : (nos.length > 45 && k < 1.2)); svg.classed('sem-rot-e', todos && k < .9); };
      zoom = d3.zoom().scaleExtent([.2, 6]).on('zoom', function (e) { camada.attr('transform', e.transform); rotulos(e.transform.k); });
      svg.call(zoom).on('dblclick.zoom', null);
      ajustar(nos, W, H, true);
      marcar();
      /* ligações em comum (tabela) */
      var comuns = nos.filter(function (n) { return n.tipo === 'p'; }).sort(function (a, b) { return b.es.length - a.es.length || a.nome.localeCompare(b.nome, 'pt'); });
      det.innerHTML = '<div class="tbl-wrap"><table class="t"><thead><tr><th>Pessoa ou entidade em comum</th><th>Tipo</th><th class="r">Entidades</th><th>Ligada a</th></tr></thead><tbody>' +
        comuns.map(function (n) { return '<tr><td><b style="font-weight:600">' + esc(n.nome) + '</b></td><td>' + (n.co ? 'Entidade sócia' : 'Pessoa') + '</td><td class="r num">' + n.es.length + '</td><td>' +
          n.es.map(function (i) { var l = links.find(function (x) { return x.source.id === n.id && x.target.id === i; }) || {};
            return esc(SUPM[i].nome) + ' <small>(' + [l.soc ? 'sócio' + (/%/.test(l.soc) ? ' ' + l.soc : '') : '', l.ger ? 'gerência' : ''].filter(Boolean).join(', ') + ')</small>'; }).join('<br>') + '</td></tr>'; }).join('') + '</tbody></table></div>';
    };
    var ajustar = function (nos, W, H, sem) {
      if (!nos.length) return;
      var x0 = d3.min(nos, function (d) { return d.x - d.r; }) - 40, x1 = d3.max(nos, function (d) { return d.x + d.r; }) + 140,
          y0 = d3.min(nos, function (d) { return d.y - d.r; }) - 30, y1 = d3.max(nos, function (d) { return d.y + d.r; }) + 40;
      var k = Math.min(2, .95 / Math.max((x1 - x0) / W, (y1 - y0) / H)), tr = d3.zoomIdentity.translate(W / 2 - k * (x0 + x1) / 2, H / 2 - k * (y0 + y1) / 2).scale(k);
      (sem ? svg : svg.transition().duration(450)).call(zoom.transform, tr);
    };
    var marcar = function () {
      if (!svg) return; var q = sa(achar).trim();
      svg.selectAll('.n').classed('achado', function (d) { return !!q && q.length > 1 && sa(d.nome + ' ' + (SUPM[d.id] ? SUPM[d.id].nif : '')).indexOf(q) >= 0; });
    };
    lista.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) desenhar(+b.dataset.g); });
    el.querySelector('.rede-ctl').addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b || !svg) return; var z = b.dataset.z;
      if (z === 'in') svg.transition().duration(250).call(zoom.scaleBy, 1.4);
      if (z === 'out') svg.transition().duration(250).call(zoom.scaleBy, 1 / 1.4);
      if (z === 'fit') ajustar(svg.selectAll('.n').data(), svgEl.clientWidth, svgEl.clientHeight);
      if (z === 'todos') desenhar(atual === 'todos' ? 0 : 'todos');
    });
    busca.addEventListener('input', function () {
      achar = busca.value; var q = sa(achar).trim(), prim = null;
      lista.querySelectorAll('button').forEach(function (b) { var ok = !q || G[+b.dataset.g].txt.indexOf(q) >= 0; b.hidden = !ok; if (ok && prim === null) prim = +b.dataset.g; });
      if (q.length > 1 && prim !== null && atual !== 'todos' && (atual === null || G[atual].txt.indexOf(q) < 0)) desenhar(prim); else marcar();
    });
    carregarD3().then(function () { desenhar(0); }).catch(function () { el.style.display = 'block'; el.innerHTML = networkGroups(ids); });
  }
})();
</script>
"""


def aplicar(s):
    i = s.find("</head>"); s = s[:i] + CSS + s[i:]
    j = s.rfind("</body>"); s = s[:j] + JS + s[j:]
    for a, b in [
        ("networkGroups(relIds),'span2')", "redeRelacoes(relIds),'span2')"),
        ("""return `<span style="display:inline-flex;gap:6px;align-items:center">${r.nO?`<span class="pill o">${r.nO} laranja</span>`:''}${r.nY?`<span class="pill y">${r.nY} amarelo</span>`:''}${!r.nO&&!r.nY?'<span class="pill ok">Sem alertas</span>':''}</span>`; };""",
         "return resumoResultado(r); };"),
        ("'Grupos de operadores que partilham sócios, gerentes ou administradores. Passe o cursor sobre os nós.'",
         "'Entidades adjudicatárias ou convidadas que partilham sócios, gerentes ou administradores. Escolha um grupo; passe o cursor para destacar as ligações, arraste para mover, use a roda do rato para aproximar e clique numa entidade para abrir a ficha.'"),
    ]:
        assert a in s, a[:60]
        s = s.replace(a, b)
    return s

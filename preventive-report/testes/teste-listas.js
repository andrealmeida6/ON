const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
const URL = process.argv[2] || 'http://127.0.0.1:8766/preventive-report/', T = '/home/codespace/sabi-browser/testes/';
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const erros = []; p.on('pageerror', e => erros.push(e.message)); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(800);
  await p.fill('#ac-user', process.env.PR_UTILIZADOR); await p.click('.ps-acesso button[type=submit]');
  await p.waitForFunction(() => !document.querySelector('.ps-acesso'), null, { timeout: 60000 });
  await p.waitForFunction(() => CPV.length > 5000, null, { timeout: 30000 });
  console.log('CPV no catálogo:', await p.evaluate(() => CPV.length));
  await p.evaluate(() => go('#/novo')); await p.waitForTimeout(1200);
  // CPV: abre ao clicar, pesquisa sem acentos
  await p.click('#cpvIn'); await p.waitForTimeout(300);
  console.log('CPV ao clicar:', await p.evaluate(() => { const l = document.querySelector('#cpvList'); return { visivel: !l.classList.contains('hidden'), itens: l.querySelectorAll('[data-v]').length, z: getComputedStyle(l).zIndex }; }));
  await p.fill('#cpvIn', 'servicos de consultoria'); await p.waitForTimeout(300);
  const prim = await p.evaluate(() => [...document.querySelectorAll('#cpvList [data-v]')].slice(0, 3).map(d => d.textContent.trim()));
  console.log('CPV "servicos de consultoria":', prim);
  await p.locator('#cpvList [data-v]').first().dispatchEvent('mousedown'); await p.waitForTimeout(500);
  console.log('F.cpv:', await p.evaluate(() => F.cpv), '| campo:', await p.inputValue('#cpvIn'));
  await p.click('#cpvIn'); await p.waitForTimeout(300);
  console.log('CPV reaberto com valor, itens:', await p.evaluate(() => document.querySelectorAll('#cpvList [data-v]').length));
  await p.keyboard.press('Escape');
  await p.screenshot({ path: T + 'cpv.png' });
  // Todas as listas em todos os passos do formulário
  const rel = [];
  for (let st = 0; st < 4; st++) {
    await p.evaluate(s => { if (s < STEPS.length) { FSTEP = s; drawForm(); } }, st); await p.waitForTimeout(600);
    rel.push(...await p.evaluate(s => [...document.querySelectorAll('#app select')].map(sel => {
      const campo = sel.multiple ? sel.parentNode.querySelector('[data-ms2], .ms2, .ss-campo') : sel.parentNode.querySelector('.ss-campo');
      return { passo: s, k: sel.dataset.k || sel.id, multiplo: sel.multiple, escondida: getComputedStyle(sel).display === 'none', comPesquisa: !!campo };
    }), st));
  }
  console.log('listas do formulário:', JSON.stringify(rel));
  // testar pesquisa em cada lista simples com opções
  for (const k of ['proc', 'tipo', 'fund']) {
    await p.evaluate(() => { FSTEP = STEPS.indexOf(STEPS.find(x => /procedimento/i.test(x))) ; if (FSTEP < 0) FSTEP = 1; if (!F.proc) F.proc = Object.keys(TIPOS_PROC)[0]; drawForm(); }); await p.waitForTimeout(500);
    const campo = p.locator(`select[data-k="${k}"]`).locator('xpath=preceding-sibling::div[contains(@class,"ss-campo")]');
    if (!await campo.count()) { console.log(k, 'sem campo'); continue; }
    await campo.click(); await p.waitForTimeout(250);
    console.log(k, await p.evaluate(() => { const pp = document.querySelector('.ss-pop'); return pp ? { pesquisa: !!pp.querySelector('input'), opcoes: pp.querySelectorAll('.ss-op').length, z: getComputedStyle(pp).zIndex } : 'não abriu'; }));
    await p.keyboard.press('Escape'); await p.waitForTimeout(150);
  }
  // Análises: filtros múltiplos
  await p.evaluate(() => go('#/analises')); await p.waitForTimeout(1500);
  for (const k of ['anos', 'proc', 'un', 'cpv', 'forn', 'rot']) {
    await p.click(`.ms[data-k="${k}"] button`); await p.waitForTimeout(250);
    const r = await p.evaluate(() => { const pp = document.querySelector('.ms-pop'); return pp ? { pesquisa: !!pp.querySelector('.ms-busca'), opcoes: pp.querySelectorAll('label').length, z: getComputedStyle(pp).zIndex } : 'não abriu'; });
    console.log('filtro', k, JSON.stringify(r));
    await p.keyboard.press('Escape'); await p.mouse.click(5, 880); await p.waitForTimeout(150);
  }
  // Chat: Enviar como
  const pid = await p.evaluate(() => PEDIDOS[0] && PEDIDOS[0].id);
  if (pid) { await p.evaluate(id => go('#/pedido/' + encodeURIComponent(id)), pid); await p.waitForTimeout(1200);
    console.log('chat chAs:', await p.evaluate(() => { const s = document.querySelector('#chAs'); return s ? { opcoes: s.options.length, comPesquisa: !!s.parentNode.querySelector('.ss-campo') } : 'sem chat aberto'; })); }
  // Outras: selects fora do formulário
  console.log('selects sem pesquisa na página atual:', await p.evaluate(() => [...document.querySelectorAll('select')].filter(s => getComputedStyle(s).display !== 'none' && s.options.length > 1).map(s => s.id || s.dataset.k || s.outerHTML.slice(0, 80))));
  console.log('erros de consola:', erros.length ? erros.slice(0, 5) : 'nenhum');
  await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

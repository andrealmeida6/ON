const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
const URL = process.argv[2] || 'http://127.0.0.1:8766/preventive-report/', T = '/home/codespace/sabi-browser/testes/';
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const erros = []; p.on('pageerror', e => erros.push(e.message)); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(800);
  await p.fill('#ac-user', process.env.PR_UTILIZADOR); await p.click('.ps-acesso button[type=submit]');
  await p.waitForFunction(() => !document.querySelector('.ps-acesso'), null, { timeout: 90000 });
  // 1. lista de pedidos
  await p.evaluate(() => go('#/pedidos')); await p.waitForTimeout(1500);
  await p.locator('#pedTable').screenshot({ path: T + 'v-pedidos.png' });
  // 2. barra das rotinas
  const pid = await p.evaluate(() => (PEDIDOS.find(x => ['done', 'cur', 'dev'].includes(x.estado)) || {}).id);
  if (pid) {
    await p.evaluate(id => go('#/pedido/' + encodeURIComponent(id)), pid); await p.waitForTimeout(2000);
    await p.mouse.wheel(0, 1400); await p.waitForTimeout(800);
    console.log('rnav vs header:', await p.evaluate(() => { const r = document.querySelector('.rnav:not(.pnav)'), h = document.getElementById('konHeader'); return r ? { rnavTop: Math.round(r.getBoundingClientRect().top), headerBottom: Math.round(h.getBoundingClientRect().bottom) } : 'sem rnav'; }));
    await p.screenshot({ path: T + 'v-rnav.png' });
  } else console.log('sem pedido com resultado');
  // 3. rede
  await p.evaluate(() => go('#/analises')); await p.waitForTimeout(2000);
  const card = p.locator('.card', { hasText: 'Rede de entidades relacionadas' }).last();
  await card.scrollIntoViewIfNeeded(); await p.waitForFunction(() => document.querySelector('#redeRel svg .n'), null, { timeout: 30000 });
  await p.waitForTimeout(800);
  await p.evaluate(() => { const t = document.querySelector('.rede-tela'); window.scrollBy(0, t.getBoundingClientRect().top - 160); }); await p.waitForTimeout(400); await p.locator('.rede-tela').screenshot({ path: T + 'v-rede1.png' });
  await p.click('#redeRel .rede-lista button[data-g="2"]'); await p.waitForTimeout(600); await p.locator('#redeRel .n.e').first().hover(); await p.waitForTimeout(400);
  await p.locator('.rede-tela').screenshot({ path: T + 'v-rede-hover.png' });
  await p.click('#redeRel [data-z="todos"]'); await p.waitForTimeout(1500);
  await card.screenshot({ path: T + 'v-rede-todos.png' });
  await p.fill('#redeRel input', 'kpmg'); await p.waitForTimeout(800);
  console.log('grupos visíveis com "kpmg":', await p.evaluate(() => [...document.querySelectorAll('#redeRel .rede-lista button:not([hidden])')].length));
  console.log('erros:', erros.length ? erros.slice(0, 5) : 'nenhum'); await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

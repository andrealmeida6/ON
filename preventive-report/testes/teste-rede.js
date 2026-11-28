const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
const URL = process.argv[2] || 'http://127.0.0.1:8766/preventive-report/', OUT = process.argv[3] || 'rede';
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const erros = []; p.on('pageerror', e => erros.push(e.message)); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(800);
  await p.fill('#ac-user', process.env.PR_UTILIZADOR); await p.click('.ps-acesso button[type=submit]');
  await p.waitForFunction(() => !document.querySelector('.ps-acesso'), null, { timeout: 60000 });
  await p.evaluate(() => go('#/analises')); await p.waitForTimeout(2500);
  console.log(await p.evaluate(() => { const ids = SUP.filter(s => relatedOf(s.id).length).map(s => s.id); const C = relComponents(ids); return { ent: ids.length, grupos: C.length, maiores: C.slice(0, 5).map(c => c.length) }; }));
  const card = p.locator('.card', { hasText: 'Rede de entidades relacionadas' }).last();
  await card.scrollIntoViewIfNeeded(); await p.waitForTimeout(2500);
  await card.screenshot({ path: `/home/codespace/sabi-browser/testes/${OUT}.png` });
  console.log('erros:', erros.length ? erros.slice(0, 4) : 'nenhum'); await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

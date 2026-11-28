const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const erros = []; p.on('pageerror', e => erros.push(e.message));
  await p.goto('http://127.0.0.1:8766/preventive-report/'); await p.waitForTimeout(800);
  await p.fill('#ac-user', process.env.PR_UTILIZADOR); await p.click('.ps-acesso button[type=submit]');
  await p.waitForFunction(() => !document.querySelector('.ps-acesso'), null, { timeout: 60000 });
  await p.waitForFunction(() => CPV.length > 5000, null, { timeout: 30000 });
  await p.evaluate(() => { go('#/pedido/' + encodeURIComponent(PEDIDOS[0].id)); }); await p.waitForTimeout(1200);
  await p.evaluate(() => openChat(PEDIDOS[0].id)); await p.waitForTimeout(800);
  console.log('chAs:', await p.evaluate(() => { const s = document.querySelector('#chAs'); return s ? { opcoes: [...s.options].map(o => o.textContent), escondida: getComputedStyle(s).display === 'none', comPesquisa: !!s.parentNode.querySelector('.ss-campo') } : 'sem chat'; }));
  const c = p.locator('#chAs').locator('xpath=preceding-sibling::div[contains(@class,"ss-campo")]');
  if (await c.count()) { await c.click(); await p.waitForTimeout(250); console.log('pop:', await p.evaluate(() => { const pp = document.querySelector('.ss-pop'); return pp ? { pesquisa: !!pp.querySelector('input'), z: getComputedStyle(pp).zIndex } : 'não abriu'; })); }
  await p.evaluate(() => go('#/novo')); await p.waitForTimeout(800);
  await p.fill('#cpvIn', 'servicos de consultoria'); await p.waitForTimeout(300);
  console.log('CPV:', await p.evaluate(() => [...document.querySelectorAll('#cpvList [data-v]')].slice(0, 4).map(d => d.textContent.trim())));
  await p.fill('#cpvIn', '30'); await p.waitForTimeout(300);
  console.log('CPV "30":', await p.evaluate(() => [...document.querySelectorAll('#cpvList [data-v]')].slice(0, 2).map(d => d.textContent.trim())));
  await p.screenshot({ path: '/home/codespace/sabi-browser/testes/cpv.png' });
  console.log('erros:', erros.length ? erros : 'nenhum'); await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

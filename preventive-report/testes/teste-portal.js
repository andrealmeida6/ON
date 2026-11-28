// Teste do Preventive Report: entrada, dados do Supabase e vistas principais. Uso: node teste-portal.js <url> [utilizador]
const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
const URL = process.argv[2], USER = process.argv[3] || process.env.PR_UTILIZADOR;
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const erros = []; p.on('pageerror', e => erros.push(e.message)); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(1500);
  console.log('título:', await p.title());
  await p.fill('#ac-user', 'outro'); await p.click('.ps-acesso button[type=submit]'); await p.waitForTimeout(2500);
  console.log('utilizador sem acesso:', await p.locator('.ps-aviso').innerText());
  await p.fill('#ac-user', USER); await p.click('.ps-acesso button[type=submit]');
  await p.waitForFunction(() => !document.querySelector('.ps-acesso'), null, { timeout: 60000 });
  console.log('carregado:', JSON.stringify(await p.evaluate(() => ({ CT: CT.length, SUP: SUP.length, PEDIDOS: PEDIDOS.length, user: document.getElementById('uname').textContent }))));
  for (const t of ['Análises', 'Fornecedores', 'Rotinas', 'Pedidos']) {
    await p.evaluate(t => { const x = [...document.querySelectorAll('.ps-h-link, header a, header button')].find(e => e.textContent.trim() === t); x && x.click(); }, t); await p.waitForTimeout(2000);
  }
  console.log('erros de consola:', erros.length ? erros.slice(0, 5) : 'nenhum');
  await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

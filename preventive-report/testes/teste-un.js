const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
const URL = process.argv[2] || 'http://127.0.0.1:8766/preventive-report/', T = '/home/codespace/sabi-browser/testes/';
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const erros = []; p.on('pageerror', e => erros.push(e.message)); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(1000);
  await p.fill('#ac-user', process.env.PR_UTILIZADOR); await p.click('.ps-acesso button[type=submit]');
  await p.waitForFunction(() => !document.querySelector('.ps-acesso'), null, { timeout: 60000 }); await p.waitForTimeout(800);
  // nenhuma lista sem pesquisa, em todas as vistas
  const semPesquisa = async () => p.evaluate(() => [...document.querySelectorAll('select')].filter(s => !s.dataset.ss && !s.dataset.ms2).map(s => s.dataset.k || s.id || s.name || '?'));
  const vistas = {};
  for (const h of ['#/inicio', '#/pedidos', '#/analises', '#/metodologia', '#/novo']) { await p.evaluate(h => go(h), h); await p.waitForTimeout(1500); vistas[h] = await semPesquisa(); }
  console.log('listas sem pesquisa por vista:', JSON.stringify(vistas));
  // formulário: avançar até ao campo da unidade
  for (let k = 0; k < 4 && !(await p.locator('select[data-k="un"]').count()); k++) { await p.evaluate(() => { const b = [...document.querySelectorAll('button')].find(x => /Seguinte|Continuar|Próximo/.test(x.textContent)); b && b.click(); }); await p.waitForTimeout(800); }
  const campo = p.locator('select[data-k="un"]').locator('xpath=preceding-sibling::div[contains(@class,"ss-campo")]');
  console.log('campo unidade (antes):', await campo.innerText());
  await campo.click(); await p.waitForTimeout(300);
  await p.fill('.ss-pop input', 'compras'); await p.waitForTimeout(200);
  await p.locator('.ss-pop input[type=checkbox]').first().check();
  await p.fill('.ss-pop input[type=search]', ''); await p.waitForTimeout(200);
  await p.locator('.ss-pop input[type=checkbox]').nth(0).check();
  await p.waitForTimeout(300);
  console.log('F.un:', JSON.stringify(await p.evaluate(() => F.un)), '| campo mostra:', await campo.innerText());
  await p.screenshot({ path: T + 'unidades.png' });
  await p.mouse.click(1300, 150);
  // chat: "Enviar como" com pesquisa
  console.log('nomes das unidades (revisão):', await p.evaluate(() => UN_NOMES(F.un)));
  console.log('erros de consola:', erros.length ? erros.slice(0, 5) : 'nenhum');
  await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

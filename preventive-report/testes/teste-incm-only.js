const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
const URL = process.argv[2] || 'http://127.0.0.1:8766/preventive-report/', T = '/home/codespace/sabi-browser/testes/';
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const erros = []; p.on('pageerror', e => erros.push(e.message)); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(800);
  await p.fill('#ac-user', process.env.PR_UTILIZADOR); await p.click('.ps-acesso button[type=submit]');
  await p.waitForFunction(() => !document.querySelector('.ps-acesso'), null, { timeout: 60000 }); await p.waitForTimeout(600);
  // ficha: procedimentos com a INCM, cruz e Escape
  await p.evaluate(() => openFicha('502161078')); await p.waitForTimeout(1200);
  console.log('ficha:', JSON.stringify(await p.evaluate(() => ({ cruz: !!document.querySelector('.modal > .x-fechar'), seccao: [...document.querySelectorAll('.modal h3')].map(h => h.textContent).filter(t => /Procedimentos|BaseGov|entidades adjudicantes/.test(t)), linhas: document.querySelectorAll('.modal h3 + .tbl-wrap tbody tr').length, base: (document.querySelector('.modal').innerText.match(/BaseGov.{0,30}/) || [''])[0] }))));
  await p.screenshot({ path: T + 'ficha-incm.png' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(400);
  console.log('após Escape, janela aberta:', await p.locator('.modal-bg').count());
  // formulário: pesquisa de empresa sem procedimentos INCM
  await p.evaluate(() => go('#/novo')); await p.waitForTimeout(1000);
  await p.evaluate(() => { FSTEP = 3; drawForm(); }); await p.waitForTimeout(800);
  const inp = p.locator('.supIn').first();
  await inp.click(); await inp.fill('jeronimo martins'); await p.waitForTimeout(2500);
  const ops = await p.evaluate(() => [...document.querySelectorAll('.ac-list:not(.hidden) div[data-v]')].map(d => d.textContent.replace(/\s+/g, ' ').trim()).slice(0, 4));
  console.log('pesquisa "jeronimo martins":', JSON.stringify(ops));
  await p.locator('.ac-list:not(.hidden) div[data-v]').first().click(); await p.waitForTimeout(2000);
  console.log('escolhido:', JSON.stringify(await p.evaluate(() => { const s = SUPM[F.forn[0]]; return s ? { nif: s.nif, nome: s.nome, fat: Object.keys(s.fat).length, socios: s.socios.length } : null; })));
  console.log('painel:', (await p.evaluate(() => (document.querySelector('.hist-mini') || {}).innerText || '')).replace(/\s+/g, ' '));
  await inp.click(); await inp.fill('509999999'); await p.waitForTimeout(2500);
  console.log('NIF desconhecido:', JSON.stringify(await p.evaluate(() => [...document.querySelectorAll('.ac-list:not(.hidden) div[data-v]')].map(d => d.textContent.trim()).slice(0, 2))));
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  console.log('Escape fecha a lista:', await p.evaluate(() => !document.querySelector('.ac-list:not(.hidden)')));
  console.log('erros de consola:', erros.length ? erros.slice(0, 5) : 'nenhum');
  await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

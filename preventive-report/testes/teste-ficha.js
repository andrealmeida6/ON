const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
const URL = process.argv[2] || 'http://127.0.0.1:8766/preventive-report/';
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  const erros = []; p.on('pageerror', e => erros.push(e.message)); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.goto(URL); await p.waitForTimeout(1200);
  await p.fill('#ac-user', process.env.PR_UTILIZADOR); await p.click('.ps-acesso button[type=submit]');
  await p.waitForFunction(() => !document.querySelector('.ps-acesso'), null, { timeout: 60000 }); await p.waitForTimeout(1000);
  console.log('navegação:', await p.evaluate(() => [...document.querySelectorAll('#nav button')].map(b => b.textContent.trim()).join(', ')));
  console.log('dados:', JSON.stringify(await p.evaluate(() => ({ CT: CT.length, SUP: SUP.length, AQS: AQS.length }))));
  await p.evaluate(() => openFicha('502161078')); await p.waitForTimeout(1500);
  const ent = await p.evaluate(() => { const h = [...document.querySelectorAll('h3')].find(x => /Principais entidades/.test(x.textContent)); return h ? h.parentElement.innerText.replace(/\s+/g, ' ').slice(0, 400) : 'secção não encontrada'; });
  console.log('ficha KPMG, entidades:', ent);
  await p.keyboard.press('Escape'); await p.waitForTimeout(500);
  for (const t of ['Análises', 'Rotinas', 'Pedidos']) { await p.evaluate(t => { const x = [...document.querySelectorAll('#nav button')].find(e => e.textContent.trim() === t); x && x.click(); }, t); await p.waitForTimeout(1500); }
  console.log('chat, enviar como:', await p.evaluate(() => Object.values(SENDERS).map(s => s.name + ' (' + s.role + ')').join(' | ')));
  await p.evaluate(() => go('#/fornecedores')); await p.waitForTimeout(1500);
  console.log('rota /fornecedores ainda abre (ligações internas):', await p.evaluate(() => document.querySelectorAll('main table tbody tr').length), 'linhas');
  console.log('erros de consola:', erros.length ? erros.slice(0, 5) : 'nenhum');
  await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

const { chromium } = require('/home/codespace/sabi-browser/node_modules/playwright-core');
const dir = require('fs').readdirSync(process.env.HOME + '/.cache/ms-playwright').filter(d => d.startsWith('chromium-')).sort().pop();
const URL = process.argv[2] || 'http://127.0.0.1:8766/preventive-report/';
(async () => {
  const b = await chromium.launch({ executablePath: `${process.env.HOME}/.cache/ms-playwright/${dir}/chrome-linux64/chrome`, args: ['--no-sandbox'] });
  for (let i = 0; i < 5; i++) {
    const p = await b.newPage(); const tempos = {};
    p.on('requestfinished', async r => { if (/rpc\/incm_dados/.test(r.url())) { const t = r.timing(); const res = await r.response(); tempos.dados = Math.round(t.responseEnd) + ' ms, ' + res.status(); } });
    await p.goto(URL); await p.fill('#ac-user', process.env.PR_UTILIZADOR); const t0 = Date.now(); await p.click('.ps-acesso button[type=submit]');
    await p.waitForFunction(() => !document.querySelector('.ps-acesso') || /Não foi possível/.test(document.body.innerText), null, { timeout: 90000 });
    const falhou = await p.evaluate(() => /Não foi possível carregar/.test(document.body.innerText));
    console.log(`#${i + 1}`, falhou ? 'FALHOU' : 'ok', 'em', Date.now() - t0, 'ms | incm_dados:', tempos.dados);
    await p.close();
  }
  await b.close();
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

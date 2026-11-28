// Uso: node cdp.js '<código async com page, ctx>'   — corre código num browser já aberto (timeout 120 s)
const { chromium } = require('playwright-core');
const code = process.argv[2];
const t = setTimeout(() => { console.error('TIMEOUT'); process.exit(3); }, 120000);
(async () => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9222');
  const ctx = b.contexts()[0];
  const pages = ctx.pages().filter(p => p.url().startsWith('https://sabi'));
  const page = pages.find(p => !/ExportDlg|Export\.Download/.test(p.url())) || pages[0];
  page.on('dialog', d => d.accept().catch(() => {}));
  const fn = eval('(async (page, ctx) => {' + code + '})');
  const r = await fn(page, ctx);
  console.log(typeof r === 'string' ? r : JSON.stringify(r, null, 1));
  clearTimeout(t); process.exit(0);
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

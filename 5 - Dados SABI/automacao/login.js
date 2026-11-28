// Login automático no SABI Informa a partir de Codespaces secrets (SABI_USER, SABI_PASS).
// Uso: node ~/sabi-browser/login.js
// Nunca imprime as credenciais. Requer o browser remoto a correr (start-browser.sh).
const { chromium } = require('playwright-core');

const LOGIN_URL = process.env.SABI_LOGIN_URL || 'https://login.bvdinfo.com/R1/SabiInforma';
const { SABI_USER, SABI_PASS } = process.env;

(async () => {
  if (!SABI_USER || !SABI_PASS) {
    console.error('Faltam os secrets SABI_USER e/ou SABI_PASS neste Codespace.');
    process.exit(2);
  }
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
  const ctx = browser.contexts()[0];
  const page = ctx.pages()[0] || await ctx.newPage();
  await page.bringToFront();

  await page.goto(LOGIN_URL, { waitUntil: 'domcontentloaded', timeout: 60000 });
  if (/sabi\.informa\.es/.test(page.url())) {
    console.log('Já tinha sessão iniciada:', page.url());
    process.exit(0);
  }

  // Passo 1: utilizador
  const user = page.getByRole('textbox', { name: /user/i }).first();
  await user.waitFor({ timeout: 20000 });
  await user.fill(SABI_USER);
  await page.getByRole('button', { name: /continu/i }).first().click();

  // Passo 2: password
  const pass = page.locator('input[type="password"]').first();
  await pass.waitFor({ timeout: 20000 });
  await pass.fill(SABI_PASS);
  await Promise.all([
    page.waitForURL(/sabi\.informa\.es|bvdinfo\.com\/(?!R1\/SabiInforma$)/, { timeout: 60000 }).catch(() => {}),
    pass.press('Enter'),
  ]);
  await page.waitForTimeout(5000);

  if (/sabi\.informa\.es/.test(page.url())) {
    console.log('Login OK:', await page.title());
    process.exit(0);
  }
  // Ecrãs intermédios (ex.: sessão já aberta noutro sítio) ficam para decisão do utilizador.
  const msg = (await page.evaluate(() => document.body.innerText)).replace(/\s+/g, ' ').slice(0, 400);
  console.log('Login não concluído. URL:', page.url());
  console.log('Página:', msg);
  process.exit(1);
})().catch(e => { console.error('Erro:', e.message); process.exit(1); });

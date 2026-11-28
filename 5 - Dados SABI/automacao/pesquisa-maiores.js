// Monta no SABI a pesquisa: Portugal + Ativa + Volume de Negócios (último ano) >= mínimo (milhares de EUR).
// Uso: node pesquisa-maiores.js <minimo_milhares_EUR>   -> imprime a contagem de empresas
const { chromium } = require('playwright-core');
const minimo = process.argv[2];
// a versão no URL do SABI muda com as atualizações da plataforma: obtida da página aberta
let BASE = 'https://sabi.informa.es/version-20230626-21-7/';
const killer = setTimeout(() => { console.error('TIMEOUT'); process.exit(3); }, 300000);
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

(async () => {
  const b = await chromium.connectOverCDP('http://127.0.0.1:9222', { timeout: 20000 });
  const ctx = b.contexts()[0];
  const page = ctx.pages().find(p => p.url().includes('sabi.informa.es')) || ctx.pages()[0];
  page.setDefaultTimeout(30000);
  page.on('dialog', d => d.accept().catch(() => {}));
  // as posições dos botões assumem esta janela; fixar garante o mesmo resultado em qualquer ecrã
  await page.setViewportSize({ width: 1440, height: 900 });
  const v = page.url().match(/^https:\/\/sabi\.informa\.es\/version-[^/]+\//);
  if (v) BASE = v[0];
  if (!page.url().includes('sabi.informa.es')) throw new Error('sem sessão SABI aberta: faça login primeiro (node login.js)');
  const estrategia = async () => (await page.evaluate(() => { const t = document.body.innerText; const i = t.indexOf('Resultado do passo'); return i < 0 ? '' : t.slice(i, i + 900); })).replace(/\t/g, ' ').replace(/\n\s+/g, ' | ');

  await page.goto(BASE + 'Search.QuickSearch.serv?_CID=0&product=sabiinforma'); await page.waitForTimeout(3000);
  const limpar = page.locator('text="Limpar todos os passos"');
  if (await limpar.count()) { await limpar.first().click(); await page.waitForTimeout(3000); }

  // 1. Portugal
  await page.locator('text="Localização"').first().click(); await page.waitForTimeout(1200);
  await page.locator('text="País/Região"').first().click(); await page.waitForTimeout(5000);
  await page.mouse.click(41, 241); await page.waitForTimeout(4000);
  await page.mouse.click(1390, 628); await page.waitForTimeout(6000);
  // 2. Ativa
  await page.locator('text="Estado"').first().click(); await page.waitForTimeout(5000);
  await page.locator('text="Estado (Portugal)"').first().click().catch(() => {}); await page.waitForTimeout(2500);
  await page.mouse.click(25, 228); await page.waitForTimeout(4000);
  await page.mouse.click(1390, 623); await page.waitForTimeout(6000);
  log('após Portugal + Ativa:', await estrategia());

  // 3. Volume de Negócios >= mínimo (Formato Global, último ano disponível, milhares de EUR)
  const df = page.locator('text="Dados financeiros"').first(); await df.click(); await page.waitForTimeout(1200);
  const efc = await page.locator('text="Elementos financeiros chave"').first().boundingBox();
  await page.mouse.move(efc.x + 5, efc.y + 5); await page.waitForTimeout(1000);
  const g = page.locator('text="Formato Global"');
  for (let i = 0; i < await g.count(); i++) { if (await g.nth(i).isVisible()) { const bb = await g.nth(i).boundingBox(); await page.mouse.move(bb.x + 5, efc.y + 5); await page.mouse.click(bb.x + 5, bb.y + 5); break; } }
  await page.waitForTimeout(6000);
  const selVar = await page.evaluate(() => { const s = [...document.querySelectorAll('select')].find(s => [...s.options].some(o => o.text.trim() === 'Volume de Negócios')); if (!s) return null; s.id = s.id || 'selVarTmp'; return '#' + s.id; });
  if (!selVar) throw new Error('select de variável não encontrado');
  await page.selectOption(selVar, { label: 'Volume de Negócios' }); await page.waitForTimeout(3000);
  const minInput = await page.evaluate(() => { const ins = [...document.querySelectorAll('input[type=text]')].filter(i => i.offsetParent && !/SearchText/.test(i.name)); const r = ins.find(i => /min/i.test(i.name + i.id)) || ins[0]; if (!r) return null; r.id = r.id || 'minTmp'; return '#' + r.id; });
  if (!minInput) throw new Error('campo mínimo não encontrado');
  await page.fill(minInput, minimo); await page.press(minInput, 'Tab'); await page.waitForTimeout(4000);
  const okBtn = await page.evaluateHandle(() => { const c = [...document.querySelectorAll('a,img,input')].filter(e => e.offsetParent && (/OkClicked|btnOk|BnOk/i.test((e.getAttribute('href') || '') + (e.getAttribute('onclick') || '') + e.id))); return c[c.length - 1] || null; });
  if (okBtn.asElement()) await okBtn.asElement().click(); else await page.mouse.click(1390, 580);
  await page.waitForTimeout(9000);
  log('estratégia final:', await estrategia());
  clearTimeout(killer); process.exit(0);
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

// Funções comuns para montar pesquisas no SABI Informa (browser já aberto com sessão, CDP em 127.0.0.1:9222).
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');

const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const espera = (page, ms) => page.waitForTimeout(ms);

async function ligar() {
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9222', { timeout: 20000 });
  const ctx = browser.contexts()[0];
  for (const p of ctx.pages()) if (/ExportDlg|Export\.Download/.test(p.url())) await p.close().catch(() => {});
  const page = ctx.pages().find(p => p.url().includes('sabi.informa.es'));
  if (!page) throw new Error('sem sessão SABI aberta: faça login primeiro (node login.js)');
  page.setDefaultTimeout(30000);
  page.on('dialog', d => d.accept().catch(() => {}));
  await page.setViewportSize({ width: 1440, height: 900 });
  const v = page.url().match(/^https:\/\/sabi\.informa\.es\/version-[^/]+\//);
  const base = v ? v[0] : 'https://sabi.informa.es/version-20230626-21-7/';
  return { browser, ctx, page, base };
}


// Clica no botão OK de um ecrã de critério (procura o elemento; usa coordenadas só como recurso)
async function clicarOK(page, xRec, yRec) {
  const ok = await page.evaluateHandle(() => {
    const c = [...document.querySelectorAll('a,img,input')].filter(e => e.offsetParent && (
      /OkClicked|btnOk|BnOk|ButtonOk|_Ok\b|OKButton/i.test((e.getAttribute('href') || '') + (e.getAttribute('onclick') || '') + (e.id || '')) ||
      /^\s*OK\s*$/i.test(e.textContent || e.value || e.alt || '')));
    return c[c.length - 1] || null;
  });
  if (!ok.asElement()) { await page.mouse.click(xRec, yRec); return; }
  // alguns botões OK têm largura 0 (imagem por dentro): acionar o elemento diretamente
  const box = await ok.asElement().boundingBox();
  if (box && box.width > 0 && box.height > 0) await ok.asElement().click({ timeout: 10000 }).catch(() => ok.asElement().evaluate(e => e.click()));
  else await ok.asElement().evaluate(e => e.click());
}

async function inicio(s) { await s.page.goto(s.base + 'Search.QuickSearch.serv?_CID=0&product=sabiinforma'); await espera(s.page, 3000); }

async function novaPesquisa(s) {
  await inicio(s);
  const limpar = s.page.locator('a[id$="ClearAllSearch"]');
  if (await limpar.count() && await limpar.first().isVisible()) { await limpar.first().click(); await espera(s.page, 4000); }
}

// Texto da estratégia de pesquisa e total atual
async function estrategia(s) {
  return (await s.page.evaluate(() => { const t = document.body.innerText; const i = t.indexOf('Resultado do passo'); return i < 0 ? '' : t.slice(i, i + 1500); }))
    .replace(/\t/g, ' ').replace(/\n\s+/g, ' | ');
}
async function total(s) {
  const t = await s.page.evaluate(() => (document.body.innerText.match(/Total\s*:\s*([\d.]+)/) || [])[1]);
  return t ? Number(t.replace(/\./g, '')) : 0;
}

async function passoPortugal(s) {
  await s.page.locator('text="Localização"').first().click(); await espera(s.page, 1200);
  await s.page.locator('text="País/Região"').first().click(); await espera(s.page, 5000);
  await s.page.mouse.click(41, 241); await espera(s.page, 4000);
  await clicarOK(s.page, 1376, 628); await espera(s.page, 6000);
}

async function passoAtiva(s) {
  await s.page.locator('text="Estado"').first().click(); await espera(s.page, 5000);
  await s.page.locator('text="Estado (Portugal)"').first().click().catch(() => {}); await espera(s.page, 2500);
  await s.page.mouse.click(25, 228); await espera(s.page, 4000);
  await clicarOK(s.page, 1376, 623); await espera(s.page, 6000);
}

// Volume de negócios (último ano disponível) >= minimo, em milhares de EUR
async function passoVolume(s, minimo) {
  const page = s.page;
  await page.locator('text="Dados financeiros"').first().click(); await espera(page, 1200);
  const efc = await page.locator('text="Elementos financeiros chave"').first().boundingBox();
  await page.mouse.move(efc.x + 5, efc.y + 5); await espera(page, 1000);
  const g = page.locator('text="Formato Global"');
  for (let i = 0; i < await g.count(); i++) { if (await g.nth(i).isVisible()) { const bb = await g.nth(i).boundingBox(); await page.mouse.move(bb.x + 5, efc.y + 5); await page.mouse.click(bb.x + 5, bb.y + 5); break; } }
  await espera(page, 6000);
  const selVar = await page.evaluate(() => { const s = [...document.querySelectorAll('select')].find(s => [...s.options].some(o => o.text.trim() === 'Volume de Negócios')); if (!s) return null; s.id = s.id || 'selVarTmp'; return '#' + s.id; });
  if (!selVar) throw new Error('select de variável não encontrado');
  await page.selectOption(selVar, { label: 'Volume de Negócios' }); await espera(page, 3000);
  const minInput = await page.evaluate(() => { const ins = [...document.querySelectorAll('input[type=text]')].filter(i => i.offsetParent && !/SearchText/.test(i.name)); const r = ins.find(i => /min/i.test(i.name + i.id)) || ins[0]; if (!r) return null; r.id = r.id || 'minTmp'; return '#' + r.id; });
  if (!minInput) throw new Error('campo mínimo não encontrado');
  await page.fill(minInput, String(minimo)); await page.press(minInput, 'Tab'); await espera(page, 4000);
  const okBtn = await page.evaluateHandle(() => { const c = [...document.querySelectorAll('a,img,input')].filter(e => e.offsetParent && (/OkClicked|btnOk|BnOk/i.test((e.getAttribute('href') || '') + (e.getAttribute('onclick') || '') + e.id))); return c[c.length - 1] || null; });
  if (okBtn.asElement()) await okBtn.asElement().click(); else await page.mouse.click(1390, 580);
  await espera(page, 9000);
}

// Relatórios atualizados (dados financeiros e descritivos) desde uma data dd/mm/aaaa, todas as alterações exceto documentos originais
async function passoAtualizados(s, desde) {
  const page = s.page;
  await page.locator('text="Relatórios atualizados"').first().click(); await espera(page, 1500);
  await page.locator('text="Dados financeiros e descritivos"').first().click(); await espera(page, 5000);
  await page.locator('#MasterContent_ctl00_Content_UpdatedReportControl_FreeChoice').check();
  const boxes = page.locator('input[type=checkbox][name*="UpdatedReportControl"]:not([name$="OriginalDocuments"])');
  for (let i = 0; i < await boxes.count(); i++) { const b = boxes.nth(i); if (await b.isVisible() && !(await b.isChecked())) { await b.check().catch(() => {}); await espera(page, 600); } }
  await page.locator('#MasterContent_ctl00_Content_UpdatedReportControl_FromFreeText').fill(desde); await espera(page, 1200);
  await clicarOK(page, 1388, 531); await espera(page, 9000);
}

// Lista de NIF (pesquisa por Nº contribuinte)
async function passoNIFs(s, nifs) {
  const page = s.page;
  await page.locator('text="Números de identificação"').first().click(); await espera(page, 1200);
  await page.locator('text="Nº contribuinte"').first().click(); await espera(page, 4000);
  const ta = page.locator('textarea').first();
  // listas grandes: escrever o valor diretamente e ativar o botão como faz o "colar" do SABI
  await ta.evaluate((el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, nifs.join('\n'));
  await page.evaluate(() => { try { EnableSearchButtonOnPaste(); } catch (e) {} try { GraySearchButton(document.querySelector('textarea')); } catch (e) {} });
  await ta.press('End');
  await page.locator('[id="MasterContent$ctl00$Content$SelectCodeList"]').click(); await espera(page, 8000 + Math.min(20000, nifs.length * 3));
  const sel = await page.evaluate(() => (document.body.innerText.match(/([\d.]+)\s+Empresas?\s+seleccionadas?/i) || [])[1]);
  await clicarOK(page, 1390, 522); await espera(page, 8000);
  return sel ? Number(sel.replace(/\./g, '')) : 0;
}

// Expressão booleana entre passos (ex.: "1 E 2 E 3 E 4"); devolve o total
async function booleana(s, expr) {
  const page = s.page;
  const campo = await page.evaluateHandle(() => { const ins = [...document.querySelectorAll('input[type=text]')].filter(i => i.offsetParent && !/SearchText/.test(i.name)); return ins.find(i => /boolean/i.test(i.name + i.id)) || ins[ins.length - 1] || null; });
  if (!campo.asElement()) throw new Error('campo da pesquisa booleana não encontrado');
  await campo.asElement().fill(expr);
  // o botão fica por vezes tapado por uma camada de carregamento: clicar diretamente no elemento
  await page.evaluate(() => { const b = document.querySelector('img[alt*="Actualizar passo"], input[value="Actualizar"]'); if (b) b.click(); });
  await espera(page, 9000);
  return total(s);
}

// Lê os CSV de empresas já extraídos: NIF conhecidos e data do último lote
function lerBase(pasta) {
  const fich = fs.readdirSync(pasta).filter(f => /^PT_Empresas_Empresa_\d{8}(_p\d+)?\.txt$/.test(f));
  const nifs = new Set(); let ultimo = null;
  for (const f of fich) {
    const d = f.match(/_(\d{8})/)[1]; if (!ultimo || d > ultimo) ultimo = d;
    const linhas = fs.readFileSync(path.join(pasta, f)).toString('utf16le').replace(/^﻿/, '').split(/\r?\n/);
    const cab = linhas[0].split('|').map(c => c.replace(/"/g, ''));
    const i = cab.indexOf('N.º de contribuinte');
    for (const l of linhas.slice(1)) { const v = (l.split('|')[i] || '').replace(/"/g, ''); if (v) nifs.add(v); }
  }
  return { ficheiros: fich, nifs: [...nifs], ultimoLote: ultimo };
}

// Base conhecida a partir do Supabase (não depende dos CSV locais, que não estão no git): NIF e data do último lote.
// Precisa de SUPABASE_DB_URL e de python3 com psycopg. Devolve null se não for possível.
function lerBaseSupabase() {
  if (!process.env.SUPABASE_DB_URL) return null;
  try {
    const out = require('child_process').execFileSync('python3', ['-c',
      "import os,psycopg,json\nwith psycopg.connect(os.environ['SUPABASE_DB_URL']) as c:\n n=[r[0] for r in c.execute('select nif from sabi.empresas')]\n u=c.execute(\"select to_char(max(data_lote),'YYYYMMDD') from sabi.empresas\").fetchone()[0]\nprint(json.dumps({'nifs':n,'ultimoLote':u}))"],
      { encoding: 'utf8', maxBuffer: 64 << 20, timeout: 60000 });
    const b = JSON.parse(out); return b.nifs.length ? { ficheiros: ['Supabase sabi.empresas'], nifs: b.nifs, ultimoLote: b.ultimoLote } : null;
  } catch (e) { return null; }
}

module.exports = { lerBaseSupabase,  clicarOK, log, espera, ligar, inicio, novaPesquisa, estrategia, total, passoPortugal, passoAtiva, passoVolume, passoAtualizados, passoNIFs, booleana, lerBase };

// CAE Rev. 3, só códigos primários: seleciona uma lista de códigos (ex.: ['70220','62020'])
async function passoCAE(s, codigos) {
  const page = s.page, P = '#ContentContainer1_ctl00_Content_';
  await page.locator('text="Indústria"').first().click(); await espera(page, 1200);
  await page.locator('text="Classificações indústria"').first().click(); await espera(page, 6000);
  await page.selectOption(P + 'mySelect', { label: 'CAE Rev. 3' }).catch(() => {}); await espera(page, 3000);
  await page.locator(P + 'CodeType_Input_Primary').check(); await espera(page, 1500);
  for (const c of codigos) {
    await page.fill(P + 'm_ExpandableSearchBar_FreeTextEdit', c);
    await page.locator(P + 'm_ExpandableSearchBar_Find').click(); await espera(page, 6000);
    const ok = await page.evaluate(c => { const i = [...document.querySelectorAll('img[onclick*="AddRemoveSelection"]')].find(e => e.getAttribute('onclick').includes(`'${c}'`) && /check_off/.test(e.src)); if (!i) return false; i.click(); return true; }, c);
    if (!ok) throw new Error('CAE não encontrado: ' + c);
    await espera(page, 1500);
  }
  await clicarOK(page, 1390, 600); await espera(page, 9000);
}
module.exports.passoCAE = passoCAE;

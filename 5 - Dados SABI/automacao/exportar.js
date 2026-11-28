// Exportação supervisionada de uma lista SABI para CSV (UTF-16, separador |).
// Uso: node exportar.js <nifs separados por vírgula> <formato: empresa|administradores|acionistas> <nome ficheiro> <pasta destino>
// Corre só quando pedido numa sessão acompanhada; não é para agendar.
const { chromium } = require('playwright-core');
const [nifsArg, fmtArg, nome, destino] = process.argv.slice(2);
const FORMATOS = { empresa: 'PT Empresas - Empresa', administradores: 'PT Empresas - Administradores', acionistas: 'PT Empresas - Acionistas' };
// a versão no URL do SABI muda com as atualizações da plataforma: obtida da página aberta
let BASE = 'https://sabi.informa.es/version-20230626-21-7/';
const killer = setTimeout(() => { console.error('TIMEOUT global'); process.exit(3); }, 900000);
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

(async () => {
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9222', { timeout: 20000 });
  const ctx = browser.contexts()[0];
  for (const p of ctx.pages()) if (/ExportDlg|Export\.Download/.test(p.url())) await p.close().catch(() => {});
  const page = ctx.pages().find(p => p.url().includes('sabi.informa.es')) || ctx.pages()[0];
  page.setDefaultTimeout(30000);
  page.on('dialog', d => d.accept().catch(() => {}));
  // as posições dos botões assumem esta janela; fixar garante o mesmo resultado em qualquer ecrã
  await page.setViewportSize({ width: 1440, height: 900 });
  const v = page.url().match(/^https:\/\/sabi\.informa\.es\/version-[^/]+\//);
  if (v) BASE = v[0];
  if (!page.url().includes('sabi.informa.es')) throw new Error('sem sessão SABI aberta: faça login primeiro (node login.js)');
  const cdp = await browser.newBrowserCDPSession();
  await cdp.send('Browser.setDownloadBehavior', { behavior: 'allow', downloadPath: destino, eventsEnabled: true });

  // 1. Pesquisa: "atual" usa a pesquisa já montada no SABI; caso contrário, pesquisa por NIF
  await page.goto(BASE + 'Search.QuickSearch.serv?_CID=0&product=sabiinforma');
  await page.waitForTimeout(3000);
  let sel;
  if (nifsArg === 'atual') {
    sel = await page.evaluate(() => (document.body.innerText.match(/Total\s*:\s*([\d.]+)/) || [])[1]);
    log('pesquisa atual, total:', sel);
  } else {
    const limpar = page.locator('a[id$="ClearAllSearch"]');
    if (await limpar.count() && await limpar.first().isVisible()) { await limpar.first().click(); await page.waitForTimeout(4000); }
    await page.locator('text="Números de identificação"').first().click(); await page.waitForTimeout(1200);
    await page.locator('text="Nº contribuinte"').first().click(); await page.waitForTimeout(4000);
    const ta = page.locator('textarea').first();
    // lista: "nif1,nif2" ou "@ficheiro" (um NIF por linha); valor escrito diretamente (listas grandes)
    const lista = (nifsArg.startsWith('@') ? require('fs').readFileSync(nifsArg.slice(1), 'utf8') : nifsArg).split(/[\s,;]+/).filter(Boolean);
    log('NIF pedidos:', lista.length);
    await ta.evaluate((el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, lista.join('\n'));
    await page.evaluate(() => { try { EnableSearchButtonOnPaste(); } catch (e) {} });
    await ta.press('End');
    await page.locator('[id="MasterContent$ctl00$Content$SelectCodeList"]').click(); await page.waitForTimeout(12000);
    sel = await page.evaluate(() => (document.body.innerText.match(/([\d.]+)\s+Empresas?\s+seleccionadas?/i) || [])[1]);
    log('empresas selecionadas:', sel);
    await require('./lib-sabi.js').clicarOK(page, 1390, 522); await page.waitForTimeout(8000);
  }
  // Limite de controlo: nunca mais de uma exportação do SABI (15.151 empresas)
  const total = Number(String(sel || '0').replace(/\./g, ''));
  if (!total || total > 15151) throw new Error('pesquisa com ' + sel + ' empresas: fora do limite de uma exportação (15.151). Nada exportado.');

  // 2. Lista de resultados
  await page.locator('img[id$="GoToList"]').first().click();
  await page.waitForTimeout(8000);
  log('lista:', await page.title());

  // 3. Diálogo de exportação
  const antes = ctx.pages().length;
  await page.locator('text="Exportar"').first().click();
  let dlg = null;
  for (let k = 0; k < 15 && !dlg; k++) { await page.waitForTimeout(1000); dlg = ctx.pages().find(p => p.url().includes('ExportDlg')); }
  if (!dlg) throw new Error('diálogo de exportação não abriu');
  dlg.setDefaultTimeout(20000);
  dlg.on('dialog', d => { log('aviso SABI:', d.message().slice(0, 120)); d.accept().catch(() => {}); });
  await dlg.waitForLoadState('domcontentloaded'); await dlg.waitForTimeout(2000);
  const valor = await dlg.evaluate((n) => [...document.querySelector('select[name="drowDownListBoxListFormat"]').options].find(o => o.text === n)?.value, FORMATOS[fmtArg]);
  if (!valor) throw new Error('formato não encontrado: ' + FORMATOS[fmtArg]);
  await dlg.selectOption('select[name="drowDownListBoxListFormat"]', valor); await dlg.waitForTimeout(2500);
  if (fmtArg === 'empresa') await dlg.check('#chKeepOneCompanyPerLineRadio').catch(() => {});
  else { await dlg.check('#chRepeatSingleItemRadio').catch(() => {}); await dlg.check('#chRepeatSingleItem').catch(() => {}); }
  await dlg.uncheck('#chExportGUODefinition').catch(() => {});
  await dlg.uncheck('#chExportStrategy').catch(() => {});
  const todas = dlg.locator('#exportRangeAll');
  if (await todas.isEnabled().catch(() => false)) await todas.check();
  else { await dlg.fill('input[name="RANGEFROM"]', '1'); await dlg.fill('input[name="RANGETO"]', String(sel || 1).replace(/\./g, '')); }
  await dlg.locator('select').nth(4).selectOption('UTF16Delimited'); await dlg.waitForTimeout(1500);
  await dlg.locator('select').nth(5).selectOption('|');
  await dlg.uncheck('#CheckBoxNoSeparator').catch(() => {});
  await dlg.fill('#ctl00_ContentContainer1_ctl00_LowerContent_Formatexportoptions1_ExportDisplayName', nome);
  const limite = await dlg.evaluate(() => (document.body.innerText.match(/máximo de ([\d.]+) empresas/) || [])[1]);
  log('limite por exportação:', limite || 'n/d');

  // botão OK: imagem/link no canto inferior direito
  await dlg.locator("#imgBnOk").click();
  log('exportação pedida');

  // 4. Esperar pela página de download; o Chromium grava em ~/Downloads e o ficheiro é movido para <destino>
  const fs = require('fs'), path = require('path');
  const DL = path.join(require('os').homedir(), 'Downloads');
  const inicio = Date.now();
  for (let k = 0; k < 360; k++) {
    await page.waitForTimeout(2000);
    // o ficheiro pode cair em ~/Downloads ou diretamente em <destino>, por vezes com sufixo "-2"
    const novos = [DL, destino].filter(d => fs.existsSync(d)).flatMap(d => fs.readdirSync(d)
      .filter(f => f.startsWith(nome) && f.endsWith('.txt') && fs.statSync(path.join(d, f)).mtimeMs >= inicio - 1000)
      .map(f => path.join(d, f)));
    if (novos.length) {
      await page.waitForTimeout(2000);
      const final = path.join(destino, nome + '.txt');
      fs.mkdirSync(destino, { recursive: true });
      if (novos[0] !== final) { fs.copyFileSync(novos[0], final); fs.unlinkSync(novos[0]); }
      // o SABI devolve um ficheiro de 1 linha quando recusa a exportação (quota atingida)
      const conteudo = fs.readFileSync(final).toString('utf16le');
      if (/not allowed|limit is reached/i.test(conteudo.slice(0, 500))) {
        fs.unlinkSync(final);
        for (const p of ctx.pages()) if (p.url().includes('Export.Download')) await p.close().catch(() => {});
        throw new Error('SABI recusou a exportação: ' + conteudo.replace(/[\uFEFF"\r\n]/g, '').trim());
      }
      for (const p of ctx.pages()) if (p.url().includes('Export.Download')) await p.close().catch(() => {});
      log('gravado em', final); clearTimeout(killer); process.exit(0);
    }
  }
  throw new Error('sem ficheiro após 12 minutos');
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

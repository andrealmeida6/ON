const L = require('/home/codespace/sabi-browser/lib-sabi.js'); const fs = require('fs');
const killer = setTimeout(() => { console.error('TIMEOUT'); process.exit(3); }, 900000);
(async () => {
  const nac = fs.readFileSync('/workspaces/ON/6 - Dados BASE/saida/nifs_nacionais_2024_2026.txt', 'utf8').split(/\s+/).filter(Boolean);
  const base = L.lerBase('/workspaces/ON/5 - Dados SABI');
  L.log('NIF nacionais 2024-2026:', nac.length, '| já na base:', base.nifs.length);
  const s = await L.ligar(); await L.novaPesquisa(s);
  const n1 = await L.passoNIFs(s, nac); L.log('passo 1, encontrados no SABI:', n1);
  await L.passoAtiva(s); L.log('passo 2 (Ativa) feito');
  const n3 = await L.passoNIFs(s, base.nifs); L.log('passo 3, NIF já extraídos:', n3);
  L.log('ativas no SABI (1 E 2):', await L.booleana(s, '1 E 2'));
  L.log('ativas e ainda não extraídas (1 E 2 E NÃO 3):', await L.booleana(s, '1 E 2 E NÃO 3'));
  L.log('estratégia:', (await L.estrategia(s)).slice(0, 600));
  clearTimeout(killer); process.exit(0);
})().catch(e => { console.error('ERRO', String(e.message).slice(0, 300)); process.exit(1); });

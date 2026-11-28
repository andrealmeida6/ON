const L = require('/home/codespace/sabi-browser/lib-sabi.js'); const fs = require('fs');
const killer = setTimeout(() => { console.error('TIMEOUT'); process.exit(3); }, 1200000);
const ler = f => fs.readFileSync(f, 'utf8').split(/\s+/).filter(Boolean);
(async () => {
  const base = L.lerBase('/workspaces/ON/5 - Dados SABI');
  for (const [rot, f] of [['2024-2026', '/workspaces/ON/6 - Dados BASE/saida/nifs_adjudicatarios_2024_2026.txt'], ['2026', '/workspaces/ON/6 - Dados BASE/saida/nifs_adjudicatarios_2026.txt']]) {
    const lista = ler(f);
    const s = await L.ligar(); await L.novaPesquisa(s);
    const n1 = await L.passoNIFs(s, lista); await L.passoAtiva(s); await L.passoNIFs(s, base.nifs);
    L.log(`adjudicatários ${rot}: ${lista.length} | no SABI ${n1} | ativos ${await L.booleana(s, '1 E 2')} | ativos e não extraídos ${await L.booleana(s, '1 E 2 E NÃO 3')}`);
  }
  clearTimeout(killer); process.exit(0);
})().catch(e => { console.error('ERRO', String(e.message).slice(0, 300)); process.exit(1); });

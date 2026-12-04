// Conta sem exportar: Portugal + Ativa + lista de NIF, e a mesma lista com volume de negócios >= mínimo (milhares de EUR).
// Uso: node contar-corte.js <lista.txt> [minimo_mil_eur ...]
const fs = require('fs'); const L = require('./lib-sabi.js');
const [lista, ...mins] = process.argv.slice(2);
setTimeout(() => { console.error('TIMEOUT'); process.exit(3); }, 30 * 60000);
(async () => {
  const s = await L.ligar(); await L.novaPesquisa(s);
  await L.passoPortugal(s); await L.passoAtiva(s);
  const nifs = fs.readFileSync(lista, 'utf8').split(/\s+/).filter(Boolean);
  const sel = await L.passoNIFs(s, nifs);
  L.log(`lista: ${nifs.length} NIF, ${sel} no SABI, ativas: ${await L.booleana(s, '1 E 2 E 3')}`);
  let passo = 4;
  for (const m of mins) { await L.passoVolume(s, Number(m)); L.log(`  ativas com volume de negócios >= ${m} mil EUR: ${await L.booleana(s, `1 E 2 E 3 E ${passo}`)}`); passo++; }
  process.exit(0);
})().catch(e => { console.error('ERRO', e.message.slice(0, 300)); process.exit(1); });

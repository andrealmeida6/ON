// Conta (sem exportar) quantas das entidades convidadas em falta estão ativas no SABI.
// Uso: node contar-convidados.js <lista1.txt> [lista2.txt]
const fs = require('fs'); const L = require('./lib-sabi.js');
const listas = process.argv.slice(2);
setTimeout(() => { console.error('TIMEOUT'); process.exit(3); }, 30 * 60000);
(async () => {
  const s = await L.ligar(); await L.novaPesquisa(s);
  await L.passoPortugal(s); L.log('1 Portugal:', await L.total(s));
  await L.passoAtiva(s); L.log('2 Ativa:', await L.total(s));
  let passo = 3;
  for (const f of listas) {
    const nifs = fs.readFileSync(f, 'utf8').split(/\s+/).filter(Boolean);
    const sel = await L.passoNIFs(s, nifs);
    L.log(`${passo} lista ${f.split('/').pop()}: ${nifs.length} NIF, ${sel} encontrados no SABI`);
    const ativas = await L.booleana(s, `1 E 2 E ${passo}`);
    L.log(`   ativas (1 E 2 E ${passo}): ${ativas}`);
    passo++;
  }
  process.exit(0);
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

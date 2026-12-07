// Conta (sem exportar) empresas portuguesas ativas por CAE Rev. 3 primário.
// Uso: node contar-cae.js 70220 62020 ...
const L = require('./lib-sabi.js');
const codigos = process.argv.slice(2);
setTimeout(() => { console.error('TIMEOUT'); process.exit(3); }, 40 * 60000);
(async () => {
  const s = await L.ligar(); await L.novaPesquisa(s);
  await L.passoPortugal(s); L.log('1 Portugal:', await L.total(s));
  await L.passoAtiva(s); L.log('2 Ativa:', await L.total(s));
  let passo = 3;
  for (const c of codigos) {
    await L.passoCAE(s, [c]); L.log(`${passo} CAE ${c}:`, await L.total(s));
    L.log(`   ativas PT (1 E 2 E ${passo}):`, await L.booleana(s, `1 E 2 E ${passo}`));
    passo++;
  }
  process.exit(0);
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

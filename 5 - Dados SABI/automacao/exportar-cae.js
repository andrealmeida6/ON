// Exporta as entidades ATIVAS com CAE Rev. 3 primário (Portugal + Ativa + CAE), nos três formatos.
// Uso: node exportar-cae.js <cae,cae,...> <sufixo ex: 20261114_p05> <pasta>
const fs = require('fs'), path = require('path'); const { execFileSync } = require('child_process'); const L = require('./lib-sabi.js');
const [lista, suf, pasta] = process.argv.slice(2);
setTimeout(() => { console.error('TIMEOUT'); process.exit(3); }, 60 * 60000);
(async () => {
  const s = await L.ligar(); await L.novaPesquisa(s);
  await L.passoPortugal(s); await L.passoAtiva(s);
  const codigos = lista.split(',');
  await L.passoCAE(s, codigos); L.log('CAE:', codigos.join(' '));
  const n = await L.booleana(s, '1 E 2 E 3'); L.log('ativas a exportar:', n);
  if (!n || n > 15151) throw new Error('fora do limite: ' + n);
  for (const [fmt, tipo] of [['empresa', 'Empresa'], ['administradores', 'Administradores'], ['acionistas', 'Acionistas']]) {
    const nome = `PT_Empresas_${tipo}_${suf}`;
    execFileSync('node', [path.join(__dirname, 'exportar.js'), 'atual', fmt, nome, pasta], { stdio: 'inherit', timeout: 20 * 60000 });
    const f = path.join(pasta, nome + '.txt');
    if (!fs.existsSync(f)) throw new Error('sem ficheiro ' + nome + ': parar');
  }
  process.exit(0);
})().catch(e => { console.error('ERRO', e.message); process.exit(1); });

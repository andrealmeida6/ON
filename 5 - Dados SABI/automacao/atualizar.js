// Atualização controlada da base SABI, dentro de um universo fechado.
//
// Universo: Portugal + Ativa + Volume de Negócios (último ano) >= mínimo (milhares de EUR).
// Lê os CSV já extraídos (NIF conhecidos e data do último lote) e calcula no SABI:
//   - NOVAS:     empresas do universo que ainda não estão nos CSV;
//   - ALTERADAS: todas as empresas já nos CSV (universo + listas de NIF, ex.: fornecedores) com alterações desde o último lote + 1 dia.
// Por omissão só CONTA (não gasta quota). Com --exportar, exporta NOVAS + ALTERADAS numa
// exportação por formato (Empresa, Administradores, Acionistas) e para à primeira recusa.
//
// Uso: node atualizar.js <pasta dos CSV> [minimo=5000] [--exportar]
// Regras: no máximo 15.151 empresas por exportação; correr com alguém a acompanhar; não agendar.
const path = require('path');
const { execFileSync } = require('child_process');
const L = require('./lib-sabi.js');

const args = process.argv.slice(2);
const pasta = args[0];
const minimo = Number(args.find((a, i) => i > 0 && /^\d+$/.test(a)) || 5000);
const exportar = args.includes('--exportar');
const LIMITE = 15151;
const killer = setTimeout(() => { console.error('TIMEOUT global'); process.exit(3); }, 40 * 60000);

const paraData = (s) => new Date(Date.UTC(+s.slice(0, 4), +s.slice(4, 6) - 1, +s.slice(6, 8)));
const ddmmaaaa = (d) => `${String(d.getUTCDate()).padStart(2, '0')}/${String(d.getUTCMonth() + 1).padStart(2, '0')}/${d.getUTCFullYear()}`;
const aaaammdd = (d) => `${d.getUTCFullYear()}${String(d.getUTCMonth() + 1).padStart(2, '0')}${String(d.getUTCDate()).padStart(2, '0')}`;
const somaDias = (d, n) => new Date(d.getTime() + n * 86400000);

(async () => {
  if (!pasta) throw new Error('indique a pasta dos CSV');
  // a base conhecida vem do Supabase; os CSV locais são só recurso (não estão no git e perdem-se com o Codespace)
  const base = L.lerBaseSupabase() || L.lerBase(pasta);
  if (!base.ultimoLote) throw new Error('sem base: nem Supabase (SUPABASE_DB_URL) nem ficheiros PT_Empresas_Empresa_<AAAAMMDD>.txt na pasta');
  const ultimo = paraData(base.ultimoLote);
  const desde = somaDias(ultimo, 1);
  L.log(`base: ${base.nifs.length} empresas, último lote ${ddmmaaaa(ultimo)} (${base.ficheiros.join(', ')})`);
  L.log(`universo: Portugal + Ativa + volume de negócios >= ${minimo} mil EUR; alterações desde ${ddmmaaaa(desde)}`);

  const s = await L.ligar();
  await L.novaPesquisa(s);
  await L.passoPortugal(s);                 // passo 1
  await L.passoAtiva(s);                    // passo 2
  await L.passoVolume(s, minimo);           // passo 3
  const universo = await L.total(s);
  await L.passoNIFs(s, base.nifs);          // passo 4: NIF já extraídos
  await L.passoAtualizados(s, ddmmaaaa(desde)); // passo 5: alterações desde o último lote

  // Lote novo: sábado mais recente (depois do último lote) que já tem alterações publicadas
  const hoje = new Date();
  const sabados = [];
  for (let d = somaDias(ultimo, 7); d <= hoje; d = somaDias(d, 7)) sabados.push(d);
  let novoLote = null, passo = 5;
  for (const sab of sabados.reverse()) {
    await L.passoAtualizados(s, ddmmaaaa(sab)); passo++;
    const n = await L.booleana(s, String(passo));
    L.log(`alterações publicadas desde ${ddmmaaaa(sab)}: ${n}`);
    if (n > 0) { novoLote = sab; break; }
  }

  const novas = await L.booleana(s, '1 E 2 E 3 E NÃO 4');
  const alteradas = await L.booleana(s, '4 E 5');   // todas as empresas já na base (inclui fornecedores fora do universo)
  const alvo = await L.booleana(s, '(1 E 2 E 3 E NÃO 4) OU (4 E 5)');
  L.log(`universo: ${universo} | já temos: ${base.nifs.length} | NOVAS: ${novas} | ALTERADAS: ${alteradas} | a exportar: ${alvo}`);

  if (alvo !== novas + alteradas) throw new Error(`a expressão combinada deu ${alvo}, esperado ${novas + alteradas}; nada exportado`);
  if (alvo === 0) { L.log('nada para atualizar.'); clearTimeout(killer); process.exit(0); }
  if (alvo > LIMITE) throw new Error(`${alvo} empresas: acima de uma exportação (${LIMITE}). Nada exportado; reduzir o universo.`);

  // Nome dos ficheiros: lote novo, ou o mesmo lote com parte seguinte (só empresas novas)
  const fs = require('fs');
  let lote = novoLote ? aaaammdd(novoLote) : base.ultimoLote;
  let sufixo = '';
  if (!novoLote) {
    let p = 2; while (fs.existsSync(path.join(pasta, `PT_Empresas_Empresa_${lote}_p${String(p).padStart(2, '0')}.txt`))) p++;
    sufixo = `_p${String(p).padStart(2, '0')}`;
  }
  L.log(`ficheiros: PT_Empresas_<Tipo>_${lote}${sufixo}.txt`);

  if (!exportar) { L.log('SIMULAÇÃO: nada exportado. Para exportar, repetir com --exportar.'); clearTimeout(killer); process.exit(0); }

  for (const [fmt, tipo] of [['empresa', 'Empresa'], ['administradores', 'Administradores'], ['acionistas', 'Acionistas']]) {
    const nome = `PT_Empresas_${tipo}_${lote}${sufixo}`;
    L.log(`a exportar ${nome} ...`);
    try {
      execFileSync('node', [path.join(__dirname, 'exportar.js'), 'atual', fmt, nome, pasta], { stdio: 'inherit', timeout: 15 * 60000 });
    } catch (e) {
      L.log(`PAROU em ${tipo}: a exportação falhou ou foi recusada. Os formatos seguintes não foram exportados.`);
      clearTimeout(killer); process.exit(2);
    }
  }
  L.log('atualização concluída.');
  clearTimeout(killer); process.exit(0);
})().catch(e => { console.error('ERRO', String(e.message).slice(0, 400)); process.exit(1); });

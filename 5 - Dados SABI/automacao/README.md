# Automação SABI (cópia versionada de `~/sabi-browser`)

Scripts do browser remoto usados nas exportações supervisionadas do SABI Informa. A pasta de trabalho continua a ser `~/sabi-browser`, fora do repositório. Ali ficam o perfil do Chromium (com a sessão), o `node_modules` e os logs.

- Instalar: `mkdir -p ~/sabi-browser && cp * ~/sabi-browser/ && cd ~/sabi-browser && npm ci`, mais o Chromium do Playwright (`npx playwright install chromium`).
- Arrancar: `~/sabi-browser/start-browser.sh` e depois `node login.js`. O login usa os Codespaces secrets `SABI_USER` e `SABI_PASS`.
- Contar sem exportar: `node atualizar.js "<pasta CSV>" 5000` e `node contar-convidados.js <lista.txt>`.
- Exportar (sempre acompanhado e sem agendar; no máximo 15 151 empresas por exportação): `node atualizar.js "<pasta CSV>" 5000 --exportar` e `node exportar-convidados.js <lista.txt> <sufixo> "<pasta>"`.
- Os ficheiros exportados (`5 - Dados SABI/*.txt`) são dados licenciados: ficam fora do git (`.git/info/exclude`) e nunca são publicados.

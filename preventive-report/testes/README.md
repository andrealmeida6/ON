# Testes do Preventive Report (navegador sem interface)

Scripts Playwright usados para validar a página (`index.html`) localmente ou no GitHub Pages.

- Requisitos: `playwright-core` e o Chromium do Playwright, que estão em `~/sabi-browser/node_modules` e `~/.cache/ms-playwright` (ver `5 - Dados SABI/automacao/`).
- O utilizador de entrada vem da variável `PR_UTILIZADOR`, que não fica no código.
- Uso: `PR_UTILIZADOR=<utilizador> node teste-listas.js [URL]`. Por omissão, `URL` é `http://127.0.0.1:8766/preventive-report/` (servidor local `python3 -m http.server 8766` na raiz do repositório). Para o site publicado: `https://andrealmeida6.github.io/ON/preventive-report/`.
- As capturas de ecrã são gravadas em `~/sabi-browser/testes/`, fora do repositório. Apagam-se no fim com `python3 "6 - Dados BASE/limpar_trabalho.py" --limpar`.

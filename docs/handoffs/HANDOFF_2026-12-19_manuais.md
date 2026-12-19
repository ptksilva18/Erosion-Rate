# Handoff — Erosion Rate · 2026-12-19 (os manuais em português, etapa 1, e as edições em Word e em PDF)

## Estado

- O GitHub está em `2a2ab46` (o choke, publicado pelo dono). Seis commits LOCAIS por cima, no ramo
  `claude/project-thread-ty0dco`: `cf19df7` `docs` (as 8 leituras do choke confirmadas, que o dono pode ainda não ter
  aplicado), `8cfe5ec` `fix(gui)` (o **Export…** da aba Model: o SVG numa folha de 1200 unidades, o PDF a 96 ppp e a
  área exportada com os textos na escala da folha; BUGS.md §25), `3c34c8e` `docs` (os manuais em português, o
  índice, o projeto de exemplo, as figuras e as capturas, `scripts/manual_figuras.py` e `tests/unit/test_manuais.py`),
  `31ff36e` `docs` (D-2026-12-19-10, BUGS.md §25, o MAPA com `MANUAIS-EN`, a sessão, o roteiro), `bb44b39` `docs`
  (os manuais em Word e em PDF: `scripts/manual_word.py`, os quatro arquivos `docs/manual/pt/MANUAL_*.docx` e
  `.pdf`, os dois diagramas em PNG, a régua estendida) e o `docs` da D-2026-12-19-11 (a decisão, a parte 2 da sessão,
  este handoff, o roteiro com a Parte D). ⛔ sem push.
- No Linux: `SUITE: PASS passed=559`; a catraca OK (70 vigiados, 0 mudados: nenhum número mudou). No Windows: a
  catraca deve dar OK sem registro; 557 passam + 2 pulados.
- O pacote anterior (`erosion-rate-2026-12-19-manuais.bundle`, até `31ff36e`) ficou obsoleto antes de aplicado: o
  dono recebe `erosion-rate-2026-12-19-manuais-word.bundle` (NOME NOVO, de `2a2ab46`) com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_manuais.md` dentro. O PC dele deve estar limpo no `2a2ab46`, no
  `cf19df7` (o pacote das confirmações do choke) ou no `31ff36e` (o pacote anterior dos manuais): o fast-forward passa
  igual nos três.
- As 4 leituras W5 da D-2026-12-19-10 e as 4 da D-2026-12-19-11 esperam a Parte F do roteiro. A leitura do CONTEÚDO
  dos manuais é do dono, no Word ou no PDF; as correções voltam como pedido, entram no Markdown e os arquivos são
  refeitos, antes da tradução.

## Refazer o Word e o PDF (só na nuvem ou no Linux)

As ferramentas que o contêiner novo não tem: `apt-get install --no-install-recommends pandoc librsvg2-bin
texlive-xetex texlive-latex-recommended texlive-latex-extra texlive-lang-portuguese texlive-fonts-recommended lmodern
fonts-dejavu` (o pandoc tem de ser o 3.1.3, o do Ubuntu 24.04: o script confere a versão) e o mermaid do npm numa
pasta fora do repositório (`npm install mermaid@11.17.2` em `/tmp/mmd`), com o playwright do sistema.

```bash
python scripts/manual_word.py diagramas --lingua pt --mermaid /tmp/mmd/node_modules/mermaid/dist/mermaid.min.js
python scripts/manual_word.py word --lingua pt
```

Os `diagramas` só quando um bloco Mermaid muda (a régua acusa). Toda mudança num `.md` do manual ou numa figura pede
o `word` (a régua acusa pela impressão digital). Conferir o PDF renderizado (`pdftoppm`) e o .docx (as páginas pelo
LibreOffice, só para ver a paginação: o PDF dele não serve, D-2026-12-19-11 leitura 1).

## Depois do RESULTADO do dono — PowerShell, um bloco de cada vez

Depois do RESULTADO marcado e commitado (`docs: record the owner's manuals UI run`):

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -9
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=557 failed=0 errors=0
skipped=2` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. Conferir o GitHub por fetch depois do push do dono; as 8 leituras W5 (D-2026-12-19-10 e -11) voltam no RESULTADO
   (marcar CONFIRMADAS na letra, no próximo commit de docs, a partir do `main` publicado).
2. As correções do dono no texto dos manuais (lidos no Word ou no PDF), no Markdown, antes da etapa 2.
3. A etapa 2 (`MANUAIS-EN`): `docs/manual/en/` (os dois manuais em inglês; a tela do inglês nas capturas;
   `python scripts/manual_figuras.py mensagens --lingua en` e `figuras --lingua en`; `manual_word.py diagramas` e
   `word --lingua en`), a régua estendida ao inglês e o menu **Help → User manual / Technical manual** (o PDF local
   na língua da tela; o espanhol abre o inglês).
4. Depois: a F0 do CFD (o plano é outra conversa).
5. Regerar as figuras: só na nuvem ou no Linux (as fontes do Windows mudam os SVG); com `MATPLOTLIBRC` no padrão do
   matplotlib e as variáveis do Qt só no comando (remember.md). Toda mudança de tela que aparece numa figura pede
   `scripts/manual_figuras.py figuras --lingua pt`, a conferência visual e o `manual_word.py word`.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §25,
`docs/MAPA_DEBITOS.md`, `docs/manual/MANUAL.md`.

# Handoff — Erosion Rate · 2026-12-19 (os manuais do usuário e técnico em português, etapa 1)

## Estado

- O GitHub está em `2a2ab46` (o choke, publicado pelo dono). Quatro commits LOCAIS por cima, no ramo
  `claude/project-thread-ty0dco`: `cf19df7` `docs` (as 8 leituras do choke confirmadas, que o dono pode ainda não ter
  aplicado), `8cfe5ec` `fix(gui)` (o **Export…** da aba Model: o SVG numa folha de 1200 unidades, o PDF a 96 ppp e a
  área exportada com os textos na escala da folha; BUGS.md §25), `3c34c8e` `docs` (os manuais em português, o
  índice, o projeto de exemplo, as figuras e as capturas, `scripts/manual_figuras.py` e `tests/unit/test_manuais.py`)
  e o `docs` desta sessão (D-2026-12-19-10, BUGS.md §25, o MAPA com `MANUAIS-EN`, a sessão, este handoff, o roteiro).
  ⛔ sem push.
- No Linux: `SUITE: PASS passed=553`; a catraca OK (70 vigiados, 0 mudados: nenhum número mudou). No Windows: a
  catraca deve dar OK sem registro; 551 passam + 2 pulados.
- O dono recebe `erosion-rate-2026-12-19-manuais.bundle` (NOME NOVO, de `2a2ab46`) com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_manuais.md` dentro. O PC dele deve estar limpo no `2a2ab46` (ou no
  `cf19df7`, se ele aplicou o pacote das confirmações do choke: o fast-forward passa igual).
- As 4 leituras W5 da D-2026-12-19-10 esperam a Parte F do roteiro. A leitura do CONTEÚDO dos manuais é do dono, no
  GitHub depois do push (lá o LaTeX e o Mermaid aparecem formatados); as correções voltam como pedido e entram antes
  da tradução.

## Depois do RESULTADO do dono — PowerShell, um bloco de cada vez

Depois do RESULTADO marcado e commitado (`docs: record the owner's manuals UI run`):

```powershell
Set-Location 'E:\Erosion Rate'
git --no-pager status -s
git --no-pager log --oneline -7
$env:PUSH_GATE_DRY = "1"
& .\scripts\push_gate.ps1
Remove-Item Env:PUSH_GATE_DRY
```

⛔ PARE se o `status` listar algo, ou se o ensaio não terminar em `SUITE: PASS passed=551 failed=0 errors=0
skipped=2` e `PUSH_GATE: ENSAIO - tudo verde`.

```powershell
& .\scripts\push_gate.ps1
git --no-pager ls-remote origin refs/heads/main
git --no-pager rev-parse HEAD
```

O veredito: o `ls-remote` = o `rev-parse HEAD`.

## Próximo

1. Conferir o GitHub por fetch depois do push do dono; as 4 leituras W5 da D-2026-12-19-10 voltam no RESULTADO
   (marcar CONFIRMADAS na letra, no próximo commit de docs, a partir do `main` publicado).
2. As correções do dono no texto dos manuais (depois de ler no GitHub), antes da etapa 2.
3. A etapa 2 (`MANUAIS-EN`): `docs/manual/en/` (os dois manuais em inglês; a tela do inglês nas capturas;
   `python scripts/manual_figuras.py mensagens --lingua en` e `figuras --lingua en`), a régua estendida ao inglês e
   o menu **Help → User manual / Technical manual** (a página do GitHub na língua da tela, o arquivo local sem rede,
   o espanhol abre o inglês).
4. Depois: a F0 do CFD (o plano é outra conversa).
5. Regerar as figuras: só na nuvem ou no Linux (as fontes do Windows mudam os SVG); com `MATPLOTLIBRC` no padrão do
   matplotlib e as variáveis do Qt só no comando (remember.md). Toda mudança de tela que aparece numa figura pede
   `scripts/manual_figuras.py figuras --lingua pt` e a conferência visual.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §25,
`docs/MAPA_DEBITOS.md`, `docs/manual/MANUAL.md`.

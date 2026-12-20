# Handoff — Erosion Rate · 2026-12-20 (os manuais em inglês e o menu Help)

## Estado

- O GitHub está em `e1a48d6`. Três commits LOCAIS por cima, no ramo `claude/project-thread-ty0dco`: o
  `docs(manual)` dos manuais em inglês (Markdown, Word, PDF, figuras, capturas, diagramas e a régua que confere o
  inglês contra o português), o `feat(gui)` do menu Help (`gui/ajuda.py`, `MainWindow.abrir_manual`, as chaves nas
  três línguas, `tests/unit/test_menu_ajuda.py`, a Seção 6 do manual do usuário em português com o Word e o PDF) e o
  `docs` desta sessão (BUGS.md §28, a D-2026-12-20-3, `MANUAIS-EN` fechado, a sessão, este handoff, o roteiro). ⛔
  sem push.
- No Linux: `SUITE: PASS passed=602`; a catraca OK (70 vigiados, 0 mudados). No Windows: 600 passam + 2 pulados.
- O dono recebe `erosion-rate-2026-12-20-manuais-en.bundle` (NOME NOVO, de `e1a48d6`) com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_en.md` (o menu Help nas três línguas, o manual que falta,
  o Word e o PDF em inglês, 5 leituras W5).
- O RESULTADO do dono (2026-12-20 22:25 UTC) todo OK, as 5 leituras da D-2026-12-20-3 CONFIRMADAS; a suíte do
  Windows `SUITE: PASS passed=600 failed=0 errors=0 skipped=2` no `d4914a2`. O RESULTADO entrou byte a byte
  (`docs: record the owner's English manuals UI run`), e a confirmação no commit seguinte.

## Próximo

1. O push pelo `scripts/push_gate.ps1` ou, se o dono pedir, da nuvem (o PC dele traz depois o `main` com
   `git pull --ff-only`).
2. As correções de conteúdo que o dono pedir nos manuais: aplicar nas DUAS línguas (a régua cai com uma só) e
   refazer o Word e o PDF das duas.
3. `REGUA-FONTE-WINDOWS`: medir com o dono o `QT_QPA_FONTDIR` nas réguas de texto do Windows.
4. Depois: a F0 do CFD.
5. Refazer as figuras, os diagramas, o Word e o PDF: os comandos e as ferramentas em
   `docs/handoffs/HANDOFF_2026-12-19_manuais.md` (as figuras com `MATPLOTLIBRC` do venv e o Xvfb no mesmo comando;
   `--lingua en` para o inglês).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §27 e §28,
`docs/MAPA_DEBITOS.md`, `docs/manual/MANUAL.md`.

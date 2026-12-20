# Handoff — Erosion Rate · 2026-12-20 (os manuais em português na organização ISO e as linhas do SVG exportado)

## Estado

- O GitHub está em `84ee49d`. Três commits LOCAIS por cima, no ramo `claude/project-thread-ty0dco`: o `fix(gui)` do
  traço do SVG (`gui/desenhos/svg_traco.py`, BUGS.md §27), o `docs(manual)` dos manuais em português na organização
  ISO (Markdown, Word, PDF, figuras, capturas, os scripts e a régua) e o `docs` desta sessão (BUGS.md §26 e §27, a
  D-2026-12-20-2, `MANUAIS-ORGANIZACAO` fechado, a sessão, este handoff, o roteiro). ⛔ sem push.
- No Linux: `SUITE: PASS passed=569`; a catraca OK (70 vigiados, 0 mudados). No Windows: 567 passam + 2 pulados.
- O dono recebe `erosion-rate-2026-12-20-manuais-iso.bundle` (NOME NOVO, de `84ee49d`) com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_iso.md` (o SVG exportado no Word, o Word e o PDF na
  organização ISO, 8 leituras W5).
- A W5 das D-2026-12-20-1 (2) e -2 (6) CONFIRMADA pelo dono (o RESULTADO do roteiro, todo OK, 21:08 UTC; Windows
  567 passed + 2 skipped). A pedido dele («MANDA O PUSH, MELHOR», 21:09 UTC) o push saiu da nuvem, depois dos mesmos
  portões do `scripts/push_gate.ps1` rodados no Linux; o PC dele traz o `main` do GitHub com `git pull --ff-only`.

## Próximo

1. As correções de conteúdo que o dono pedir nos manuais: aplicar no Markdown e refazer o Word e o PDF.
2. A etapa 2 (`MANUAIS-EN`): os dois manuais em inglês na mesma organização (`docs/manual/en/`, as figuras e as
   capturas em inglês pelo script, `_FRENTE`/`_TRES_PRIMEIRAS`/`_BIBLIOGRAFIA` da régua já têm o inglês; o gerador
   precisa das legendas «Figure/Table» e «Edition», que ele já reconhece) e o menu Help com o PDF local.
3. `REGUA-FONTE-WINDOWS`: medir com o dono o `QT_QPA_FONTDIR` nas réguas de texto do Windows.
4. Depois: a F0 do CFD.
5. Refazer as figuras, os diagramas, o Word e o PDF: os comandos e as ferramentas em
   `docs/handoffs/HANDOFF_2026-12-19_manuais.md` (as figuras com `MATPLOTLIBRC` do venv e o Xvfb no mesmo comando).

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §26 e §27,
`docs/MAPA_DEBITOS.md`, `docs/manual/MANUAL.md`.

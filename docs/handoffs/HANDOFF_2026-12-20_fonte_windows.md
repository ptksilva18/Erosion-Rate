# Handoff — Erosion Rate · 2026-12-20 (a régua do PDF no Windows sem fonte, e a organização dos manuais pedida)

## Estado

- O GitHub está em `2a2ab46`. O dono tem aplicado até `c7a57ce` (os manuais em Word e em PDF) e o push dele foi
  RECUSADO pelo portão (2 réguas do PDF no Windows, BUGS.md §26). Três commits LOCAIS por cima, no ramo
  `claude/project-thread-ty0dco`: o RESULTADO dele do roteiro dos manuais (byte a byte), o `test(gui)` da régua do
  PDF (a plataforma nativa num processo à parte quando o processo das réguas não tem fonte) e o `docs` desta sessão
  (BUGS.md §26, as 8 leituras das D-2026-12-19-10 e -11 CONFIRMADAS, a D-2026-12-20-1, os débitos
  `MANUAIS-ORGANIZACAO` e `REGUA-FONTE-WINDOWS`, a sessão, este handoff, o roteiro). ⛔ sem push.
- No Linux: `SUITE: PASS passed=559`; a catraca OK (70 vigiados, 0 mudados). No Windows: 557 passam + 2 pulados.
- O dono recebe `erosion-rate-2026-12-20-fonte-windows.bundle` (NOME NOVO, de `2a2ab46`) com o roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_fonte_windows.md` (sem parte de tela: a régua sozinha, o ensaio do
  push e o push). O PC dele está em `c7a57ce` com o RESULTADO solto em `docs\sessions\`: o roteiro o move para
  `arquivos\` antes do fast-forward e confere o hash.
- A W5 da D-2026-12-20-1 (2 leituras) espera a confirmação, na etapa 2.

## Próximo

1. Conferir o GitHub por fetch depois do push do dono; ler as três linhas que o roteiro pede (a da régua sozinha deve
   dizer `plataforma windows`; a última linha da corrida `roteiro_manuais`, para fechar a dúvida da §26).
2. A etapa 2 dos manuais, junto: `MANUAIS-ORGANIZACAO` (o estilo das Diretivas ISO/IEC, Parte 2: as secções
   numeradas; Figura N, Tabela N e as equações numeradas com legenda e remissão no texto; o cabeçalho com título e
   revisão; no Markdown, no Word e no PDF) e `MANUAIS-EN` (os dois manuais em inglês e o menu Help com o PDF local).
   Antes: perguntar ao dono quais imagens saíram com erro (D-2026-12-20-1, leitura 2) e corrigir no gerador.
3. `REGUA-FONTE-WINDOWS`: medir, com o dono, o que muda nas réguas de texto do Windows com `QT_QPA_FONTDIR` apontando
   para as fontes do sistema (uma corrida inteira dele antes de mudar o conftest).
4. Depois: a F0 do CFD.
5. Refazer o Word e o PDF: os comandos e as ferramentas em `docs/handoffs/HANDOFF_2026-12-19_manuais.md`.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §25 e §26,
`docs/MAPA_DEBITOS.md`, `docs/manual/MANUAL.md`.

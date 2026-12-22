# Handoff — Erosion Rate · 2026-12-22 (a segunda verificação das respostas)

## Estado

- O GitHub está em `c99ff5f`. Quinze commits LOCAIS por cima, no ramo `claude/project-thread-imq7j1`: os nove do pacote da
  verificação (até `f7aa818`) e os seis desta sessão. ⛔ sem push.
- No Linux: `SUITE: PASS passed=940`; a catraca OK (79 vigiados; a referência idêntica). No Windows esperam-se 938 passed
  + 2 skipped, depois de registrar a referência do win32.
- Débitos abertos, 2: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C`, os dois da fase CFD.
- As 5 leituras da D-2026-12-22-1 estão CONFIRMADAS e verificadas de novo: três se sustentam, a 1 e a 5 ajustadas. As 3 da
  D-2026-12-22-2 estão W5, na Parte F do roteiro `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_segunda.md`.
- O pacote é `erosion-rate-2026-12-22-segunda.bundle`, de `c99ff5f`; ele leva o anterior inteiro. No PC do dono o `main` tem
  `f7aa818` e o registro da catraca do Windows: a parte 0 do roteiro o guarda num ramo e o refaz.

## O push

Os blocos de PowerShell estão no fim do roteiro, DEPOIS do RESULTADO: o commit dele, o ensaio (`PUSH_GATE_DRY`) e o push.

## Próximo

1. Com o RESULTADO: marcar as 3 leituras da D-2026-12-22-2 como CONFIRMADAS (ou ajustar) num commit de docs, e conferir o
   GitHub por fetch depois do push.
2. A F0 do CFD: SÓ quando o dono a iniciar («próximo passo, o CFD, mas quando eu inciar, ok?»). O `CHOKE-GEOMETRIA` e o
   `NORMA-APENDICE-C` fecham nela.
3. Refazer as figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, sempre nas duas línguas e com a tela
   do `xvfb` em 1920 × 1080. As capturas da janela principal mudam a cada corrida só pela hora do Messages: `git checkout`
   nelas.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §36 a §39,
`docs/MAPA_DEBITOS.md`.

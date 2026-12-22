# Handoff — Erosion Rate · 2026-12-22 (a segunda verificação das respostas)

## Estado

- PUBLICADO pelo dono em 2026-12-22 (`push_gate.ps1`): o GitHub está em `ef1a165`, conferido por fetch. Ele leva o pacote
  `erosion-rate-2026-12-22-segunda.bundle` (que já trazia o da verificação inteiro), o registro da catraca do Windows
  (`8b700a0`) e o RESULTADO do roteiro (`ef1a165`).
- Um commit LOCAL por cima, o destas confirmações, no ramo `claude/project-thread-imq7j1`: vai no próximo pacote.
- No Linux: `SUITE: PASS passed=940`; a catraca OK (79 vigiados; a referência idêntica). No Windows, no ensaio do push:
  `SUITE: PASS passed=938 failed=0 errors=0 skipped=2` e a catraca OK.
- Débitos abertos, 2: `CHOKE-GEOMETRIA` e `NORMA-APENDICE-C`, os dois da fase CFD.
- As 5 leituras da D-2026-12-22-1 estão CONFIRMADAS e verificadas de novo: três se sustentam, a 1 e a 5 ajustadas. As 3 da
  D-2026-12-22-2 estão CONFIRMADAS (o RESULTADO: `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-22_segunda_RESULTADO.md`; a
  linha da suíte ficou «COLE_AQUI» nele, e o dono a mandou na conversa, na saída do ensaio). Nenhuma leitura W5 pendente
  desta fase.

## Próximo

1. A F0 do CFD: SÓ quando o dono a iniciar («próximo passo, o CFD, mas quando eu inciar, ok?»). O `CHOKE-GEOMETRIA` e o
   `NORMA-APENDICE-C` fecham nela.
2. O próximo pacote sai de `ef1a165` e leva o commit destas confirmações.
3. Refazer as figuras, o Word e o PDF: `docs/handoffs/HANDOFF_2026-12-19_manuais.md`, sempre nas duas línguas e com a tela
   do `xvfb` em 1920 × 1080. As capturas da janela principal mudam a cada corrida só pela hora do Messages: `git checkout`
   nelas.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §36 a §39,
`docs/MAPA_DEBITOS.md`.

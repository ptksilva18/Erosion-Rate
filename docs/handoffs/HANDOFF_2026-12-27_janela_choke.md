# Handoff — Erosion Rate · 2026-12-27 (a janela da areia num choke)

## Estado

- Três commits em cima do instalador (`c79592b`): o aviso no programa, os manuais e os registros. Nenhum número muda. O roteiro é o da seção e do choke (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_secao_choke.md`), com um passo e duas leituras a mais: as 9 da D-2026-12-26-1 e as 2 da D-2026-12-27-1 são W5.
- A suíte no Linux: 3555 passaram e 4 foram puladas, nenhuma falha. No computador do dono, numa cópia à parte: 3547 passaram, 12 foram puladas, nenhuma falha.
- A catraca do Windows está registrada: quatro módulos vigiados mudaram (um limite novo, um aviso e o texto de dois), e a referência de números é a mesma.
- Débitos abertos: nenhum.
- ⛔ **A F8 não**: «o F8 vamos em uma nova revisão daqui a um tempo».

## Próximo

1. O instalador monta-se do último commit do pacote `erosion-rate-2026-12-27-lancamento.bundle` e fica em `arquivos\instalador_1.0.0\`, no computador do dono; um commit a mais antes da etiqueta pede outra montagem (`docs/LANCAMENTO.md`). O roteiro que traz os commits é o do instalador.
2. Conferir os três RESULTADOS do dono, e só então o push, que é dele.

## Avisos para quem continua

- **O erro entre os pedaços de uma janela não vê o que muda mais devagar do que ela.** Duas corridas do mesmo caso, com números de processos diferentes, são a conferência honesta.
- **O pico do choke do exemplo não é um número só**: 0.129 a 0.188 mm/ton em janelas de 100 D/U, 0.157 na de 300. Cite-o com a janela ao lado.
- **Uma corrida no tempo que o computador cortou continua-se com o mesmo comando**: os instantes gravados até à queda estavam inteiros. Se os dois últimos estivessem partidos, o programa voltava ao fim da corrida anterior (`_de_onde_partir`, `execucao/simular_tempo.py`): copie a pasta `no_tempo` antes de continuar.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §52, §54 e §55, `docs/MAPA_DEBITOS.md`.

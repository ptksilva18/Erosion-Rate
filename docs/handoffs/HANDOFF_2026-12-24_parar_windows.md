# Handoff — Erosion Rate · 2026-12-24 (o parar no Windows: o push recusado e o conserto)

## Estado

- O GitHub está em `dbb2dde`. O dono tem no `main` dele `075d5ae`: o pacote dos três (o ricochete, o escoamento no tempo e o fluido que se comprime), a referência do Windows e os três RESULTADOs, todos ok, com as 32 leituras confirmadas.
- O push dele foi RECUSADO: 1 de 2449 réguas caiu, a que confere que nenhum processo continua depois do parar. É um defeito do programa, publicado desde a F3 (BUGS.md §48).
- Três commits por cima de `075d5ae`: as leituras confirmadas (`docs`), o conserto (`fix(execution)`) e esta sessão (`docs`). O dono recebe-os em `erosion-rate-2026-12-24-parar-windows.bundle`, sem roteiro de tela: nada muda na tela nem nos números.
- A suíte: no Linux, 2461 passed + 4 skipped; no Windows, no computador do dono, 2453 passed + 12 skipped.
- Débitos abertos, 4, os mesmos.

## Onde está cada coisa

- `execucao/grupo_windows.py`: o grupo de processos do Windows (abrir suspenso, entrar, andar; e encerrar esperando cada um). `execucao/arvore.py` chama-o, e trata do Linux.
- As réguas: `tests/unit/test_execucao_processo.py`. Duas só correm no Windows.
- A medição do parar: `arquivos/261224_parar_medir2.py` (serve ao código de antes e ao novo).

## Próximo

1. Conferir o GitHub depois do push do dono.
2. A F5 continua: a sonda na malha (`CFD-SONDA-MALHA`), o choke (`CHOKE-GEOMETRIA`) e a vista 3D de cada componente, num pacote só com um roteiro. Depois dela, esperar: o dono pediu que a F6 não comece sem a palavra dele.

## Avisos para quem continua

- **No Windows, a conta de processos de um grupo não diz que eles acabaram**: chega a zero alguns milissegundos antes. Só o próprio processo o diz.
- **Uma sequência de muitas chamadas ao sistema é lenta com o programa ocupado**: cada uma espera a vez do Python. 5 300 chamadas levavam minutos.
- Um defeito que depende do instante aparece uma vez em centenas: medir com o programa ocupado, e com um atraso posto no lugar certo, e não só repetir a régua.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `BUGS.md` §47 e §48, `docs/MAPA_DEBITOS.md`, e o handoff do fluido que se comprime (`HANDOFF_2026-12-24_cfd_compressivel.md`).

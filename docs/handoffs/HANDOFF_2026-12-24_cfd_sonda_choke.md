# Handoff — Erosion Rate · 2026-12-24 (a fase CFD, o fim da etapa F5: a sonda, o choke e a vista 3D dos componentes)

## Estado

- A F5 está inteira no código: o escoamento no tempo, o fluido que se comprime, a sonda, o choke e a vista 3D de cada componente. O dono deu início à F6 e à F7 em 2026-12-25; ⛔ **a F8 não**: «Não fazer a F8 ainda.»
- Este pacote traz a terceira, a quarta e a quinta partes, em cima de `b4bf8bb`, com um roteiro só. O roteiro voltou todo ok (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_cfd_sonda_choke_RESULTADO.md`), as 15 leituras da D-2026-12-24-4 estão CONFIRMADAS, e o dono publicou: GitHub `7b6b4dd`.
- A suíte: no Linux 2679 passed e 4 skipped, no Windows (uma cópia no computador do dono) 2671 passed e 12 skipped, sem falha nos dois.
- Débitos abertos, 2: `NORMA-APENDICE-C` (em curso; falta a parede que recua com a perda, a F6 do plano, opcional) e `DES-ROTA-NUMEROS`.

## Onde está cada coisa

- `docs/ARQUITETURA.md`, «A sonda e o choke no CFD»: os módulos, na ordem em que a conta passa por eles.
- `core/cfd/haste.py` e `core/cfd/sonda/`; `caso_choke.py`, `guarnicao.py` e `core/cfd/choke/`; o que têm em comum, `core/cfd/avulsas/` e `core/cfd/livre/`.
- Na tela: `gui/dialogs/cfd_sonda.py`, `gui/dialogs/cfd_choke.py`, `gui/tipos/linhas_haste.py`, `linhas_choke.py`, `linhas_base.py`, `gui/graficos/partes_cfd.py`; a vista 3D, `core/geometria/componente_3d.py`.
- As medições: `arquivos/261224_*.py` e `261225_*.py` (a lista está na sessão).

## Próximo

1. Conferir o RESULTADO do dono e o push dele, e marcar as leituras confirmadas (um commit de docs).
2. Esperar que o dono diga quando a F6 começa. No plano dele: a F6, a parede que recua com a perda (opcional); a F7, as camadas do flexível com a carcaça; a F8, a análise estrutural, se for essa a escolha da decisão D7 do plano.

## Avisos para quem continua

- **Uma malha com avulsas não tem estação nem lugar na seção para todas as células**: quem lê um campo pergunta à malha (`ordem_avulsas.py`, `parede_avulsas.py`), e nunca refaz a conta de `malha_bloco.py`.
- **As células encostadas na haste e na gaiola têm de ter a altura igual em toda a volta**: foi a proporção que as torceu (BUGS.md §49, achado 1). Quem mexer em `desenho.py` ou em `grades.py` mede a não ortogonalidade nos cantos dos limites, e não só no caso do meio.
- **Num choke com um gás que se comprime, o Courant fica em 20**: com 40 a conta divergiu a 2.9 D/U.
- **Uma janela curta num choke dá a erosão de um momento dele** (BUGS.md §49, achado 16): ⛔ encurtar a do exemplo para a corrida acabar mais cedo.
- **A malha de um choke com uma galeria estreita pode sair torcida** (3 em 54 sorteados): o verificador recusa-a, e o manual diz o que mudar.
- **Medidas da guarnição são do fabricante**: não pôr valor sugerido em nenhuma, nem no diâmetro da haste.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («A sonda e o choke no CFD»), `BUGS.md` §46 a §49, `docs/MAPA_DEBITOS.md`.

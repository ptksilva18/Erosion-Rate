# Handoff — Erosion Rate · 2026-12-26 (a licença e o instalador do primeiro lançamento)

## Estado

- O primeiro lançamento, a 1.0.0, está pronto para o roteiro do dono (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_instalador.md`), em cima dos acabamentos (§53) e do corte da carcaça (§52). As 6 leituras da D-2026-12-26-4 são W5.
- A suíte: 3551 passaram e 4 foram puladas no Linux; no computador do dono, numa cópia à parte, 3542 passaram, 12 foram puladas e uma caiu, a das barras dos caminhos (BUGS.md §54), que já passa. 294 módulos vigiados.
- O instalador monta-se do último commit deste pacote e fica em `arquivos\instalador_1.0.0\`, no computador do dono, com o `SHA256SUMS.txt`. O ensaio passou com este código.
- Débitos abertos: nenhum.
- ⛔ **A F8 não**: «o F8 vamos em uma nova revisão daqui a um tempo».

## Onde está cada coisa

- `docs/ARQUITETURA.md`, «O pacote do Windows»; os passos de um lançamento, `docs/LANCAMENTO.md`; o texto da página, `docs/lancamentos/v1.0.0.md`.
- O que a licença de cada parte pede: `THIRD_PARTY_NOTICES.txt` e a D-2026-12-26-4.

## Próximo

1. Conferir os três RESULTADOS do dono, e só então o push, que é dele.
2. A página do lançamento, com a etiqueta no commit publicado e as duas fontes GPL ao lado do instalador (`docs/LANCAMENTO.md`, passo 5).
3. Um commit de docs com os RESULTADOS e as leituras confirmadas, depois da etiqueta.

## Avisos para quem continua

- **O instalador é o do commit que leva a etiqueta.** Um commit a mais antes dela, mesmo de docs, pede outra montagem.
- **O solver abre bibliotecas pelo nome, e não avisa quando uma falta**: só uma simulação no Windows o mostra. Um executável ou uma função nova do solver entra em `instalador/solver.json` e prova-se com o `ensaio.py`.
- **`sys.executable` empacotado é o programa**: nada pode abrir outro processo com `-m`.
- **O Wine não abre o instalador na nuvem**: monta-se e ensaia-se num Windows.
- **O ensaio não mostra as telas do instalador** nem o pedido do Microsoft MPI: conferem-se à mão.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §54, `docs/MAPA_DEBITOS.md`.

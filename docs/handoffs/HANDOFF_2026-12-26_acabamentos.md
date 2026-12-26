# Handoff — Erosion Rate · 2026-12-26 (os acabamentos da primeira versão pública)

## Estado

- Os acabamentos estão inteiros no código, em cima do publicado (GitHub `20441fd`). Têm um roteiro (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-26_acabamentos.md`) e esperam o RESULTADO: as 8 leituras da D-2026-12-26-2 são W5.
- A suíte: no Linux 3435 passaram e 33 foram puladas; no computador do dono, numa cópia à parte, 3456 passaram e 12 foram puladas; nenhuma falha. 291 módulos vigiados, e a referência da catraca idêntica: número nenhum mudou.
- Débitos abertos: nenhum. `DES-ROTA-NUMEROS` fechou aqui.
- ⛔ **A F8 não**: «o F8 vamos em uma nova revisão daqui a um tempo».

## Onde está cada coisa

- `docs/ARQUITETURA.md`: os ícones e os textos dos desenhos.
- Os ícones: `gui/icones/`; o do Windows, `scripts/gerar_icone.py` e `instalador/erosion_rate.ico`. O About: `gui/dialogs/sobre.py`; a versão, `gui/versao.py`, e só lá.
- De que lado se escreve um texto: `core/geometria/lado_livre.py`; em 2D, `TextoDoDesenho` (`gui/desenhos/cena.py`); em 3D, `TextoAoLado` (`gui/vista3d/vista3d.py`).
- As impressões digitais do CFD: `core/cfd/digital.py`.
- As medições: `arquivos/261226_*.py` (a lista está na sessão).

## Próximo

1. Por cima deste pacote entram, por esta ordem, o conserto do corte da carcaça exata (BUGS.md §52, D-2026-12-26-1) e o instalador com as licenças (§54, D-2026-12-26-4). O push é um só, depois do último.
2. Conferir o RESULTADO do dono e marcar as 8 leituras confirmadas (um commit de docs, que segue no pacote seguinte).

## Avisos para quem continua

- **O About lê `LICENSE` e `THIRD_PARTY_NOTICES.txt` da raiz.** Os dois chegam com o pacote do instalador; até lá a janela diz o arquivo que falta.
- **`QLabel.heightForWidth` nunca dá menos que a altura mínima já posta**: antes de medir de novo, põe-se o mínimo em 0 (`RotuloInteiro`).
- **Duas impressões digitais comparam-se com `digital.mesma`**, nunca com `==`: outro computador dá outro último bit.
- **Um commit local no computador do dono** (o registro da catraca, o RESULTADO) impede o `merge --ff-only` do pacote seguinte: a referência do Windows vai no pacote, e o RESULTADO volta pela conversa.
- **O `QSvgGenerator` supõe 72 pontos por polegada**: sem `setResolution`, os textos saem a três quartos do tamanho e as linhas não.
- **As figuras dos manuais fazem-se com o `xvfb` em 1920 × 1000**; com outra altura as janelas saem de outro tamanho.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md`, `BUGS.md` §53, `docs/MAPA_DEBITOS.md`.

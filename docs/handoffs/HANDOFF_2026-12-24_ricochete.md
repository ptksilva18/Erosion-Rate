# Handoff — Erosion Rate · 2026-12-24 (a fase CFD: o ricochete medido e as trajetórias do programa)

## Estado

- O GitHub está em `dbb2dde` (a F4, publicada pelo dono em 2026-12-23). O pacote desta etapa sai dele: `erosion-rate-2026-12-24-ricochete.bundle`, com as confirmações da F4
  (`2b60e52`) embaixo.
- O roteiro voltou todo ok (`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-24_ricochete_RESULTADO.md`), e as 11 leituras da D-2026-12-24-1 estão CONFIRMADAS. À espera do dono: o push pelo `push_gate.ps1`, com os outros dois, no pacote do que se comprime.
- A suíte: no Linux, no commit `33b2760`, 2262 passed + 2 skipped; no Windows, no computador do dono, 2252 passed + 12 skipped, no mesmo commit.
- Débitos abertos, 5: `CHOKE-GEOMETRIA`, `NORMA-APENDICE-C` (em curso), `DES-ROTA-NUMEROS`, `CFD-SONDA-MALHA` e `CFD-ESCOAMENTO-NO-TEMPO`. Fechou `CFD-RICOCHETE`.
- O critério do plano, o fator 2 no E-1 e no E-2: o E-1 dá 0.92 vez o medido e o E-2, 2.08 ± 3.3 %, na beira. 7 dos 14 ensaios saem dentro dele; em 11 a conta dá menos que o medido, e a causa mais provável é a equação da erosão, que não tem a forma do grão. Falta aí um K e um n de cada par de areia e material. A parede áspera de um aço sem acabamento, medida em outro ensaio, também aproxima: com ela as constantes ficam em 10 dos 14 (manual técnico, Tabela 11).

## Onde está cada coisa

- `core/cfd/tetraedros.py` (cada célula em doze tetraedros, e onde está um ponto), `meio_do_grao.py` (o fluido e a parede que o grão encontra: a lei de parede, a altura em cima da parede
  lisa, o vão dela até a face plana), `meio_disco.py` (o mesmo no disco, lido por vários processos), `trajetoria.py` (o movimento, o choque, o grão que escorrega), `flutuacao.py` (a turbulência
  que o grão encontra: a equação de Langevin normalizada), `ricochete.py` (os três
  modelos e a aspereza), `sorteio.py` (o acaso de cada grão), `lancamento.py` (de onde cada um parte e a impressão digital dos choques).
- `execucao/levar_graos.py`: os processos do Python que levam os grãos; `simular_areia.py`: as rodadas, até o pico assentar.
- `gui/dialogs/cfd_areia.py`: a aba **Sand**; `gui/tipos/linhas_areia.py`: as linhas dela na tabela de resultados.
- Saíram `core/cfd/escrita_areia.py` e `fluido_do_grao.py`: o solver faz a malha e o escoamento, e já não leva grãos. Ele fica nas réguas, como conferência
  (`tests/unit/test_areia_de_verdade.py`).
- As medições: `arquivos/261224_valida_ricochete.py`, `261224_sensibilidade_areia.py`, `261224_medidas_manual.py`,
  `261224_grao_fino.py` e `261224_iscas_ricochete.py`.

## Próximo: a F5 do plano

Em partes, uma de cada vez: o escoamento no tempo para os componentes de hoje (`CFD-ESCOAMENTO-NO-TEMPO`), com a areia nele, que já começou num ramo à parte e NÃO vai neste pacote; o caminho
compressível, quando o Mach pedir; a sonda dentro da malha (`CFD-SONDA-MALHA`), que pede as medidas dela; e o choke inteiro (`CHOKE-GEOMETRIA`): as dimensões da gaiola, o desenho e o CFD dele, sempre no tempo (C.4).

## Avisos para quem continua

- ⛔ Ajustar uma restituição, a aspereza ou um coeficiente de um modelo de ricochete para acertar um ensaio de erosão. Um modelo novo entra com a fonte lida, e a fonte, na régua.
- **A literatura troca as restituições de Grant e Tabakoff** (BUGS.md §45, 4). Quem as copiar de um artigo confira os extremos: de frente, a perpendicular fica em 0.2; rente, a paralela tende a 1.
- **O grão que escorrega** é o mais difícil da conta: três critérios antes do que ficou contavam choques falsos (BUGS.md §45, 5). A régua que os pega é a que conta os choques de um grão que
  desliza com dois passos diferentes. Quem mexer em `_bater` ou em `Junto.vao` corra `tests/unit/test_cfd_trajetoria.py` e `test_cfd_areia_no_fundo.py`.
- **A turbulência** tem de deixar espalhado por igual um grão que segue o fluido: é a prova de qualquer modelo dela (`test_quem_segue_o_fluido_fica_espalhado_por_igual`, e
  `arquivos/261224_grao_fino.py` num escoamento de verdade). Os redemoinhos sorteados um a um, os da F4 e os de muitos programas, não passam nela.
- Quem mudar o movimento, o choque ou de onde os grãos partem sobe `lancamento.VERSAO`; quem mudar a medida, `resultado_areia.VERSAO`. É o que marca como velha a erosão gravada antes.
- O resultado é o mesmo ao bit com qualquer número de processos, porque o sorteio é do grão, do lugar dele na sequência e da vez dele, e não do processo. Uma conta nova com acaso usa
  `sorteio.py`, e nunca `numpy.random`.
- A impressão digital de uma malha muda no último bit entre o Windows e o Linux: um caso levado de um sistema para o outro aparece como de outras entradas. O escoamento continua certo.
- Uma régua que usa o solver em paralelo fica trinta vezes mais lenta com outra conta a ocupar os núcleos.

## Para ler primeiro

`remember.md` e `docs/DECISOES.md` INTEIROS, `CLAUDE.md`, `docs/ARQUITETURA.md` («A areia e a erosão do CFD»), `BUGS.md` §41 a §45, `docs/MAPA_DEBITOS.md`.

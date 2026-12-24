# Sessão 2026-12-24 — a fase CFD, etapa F5, primeira parte: o escoamento que muda no tempo (D-2026-12-24-2, BUGS.md §46)

## O ponto de partida

O ramo `claude/project-thread-k1wonf` em `4d3f6ad`, o fim da etapa do ricochete, entregue ao dono no mesmo dia e ainda à espera do roteiro e do push dele. O GitHub está em `dbb2dde` (a F4).

O débito `CFD-ESCOAMENTO-NO-TEMPO` vinha da F3: um tê com a perna cega de 0.2 D não tem escoamento parado neste modelo. O plano que o dono aceitou põe o transiente na F5, antes do caminho compressível, da sonda na malha e do
choke; ele confirmou a ordem: «vamos manter o plano atual das fases».

## O que se fez

1. A simulação no tempo, a continuar do permanente, com o solver instalado, em paralelo e sem terminal: segunda ordem no tempo, o passo pelo número de Courant (`core/cfd/numerica_no_tempo.py`, `execucao/simular_tempo.py`).
2. O fim dela pelo erro das médias, com um começo que nunca conta e uma janela inteira depois (`core/cfd/media_no_tempo.py`, `assentou_no_tempo.py`).
3. A areia levada de instante em instante pela janela gravada, com a derivada da velocidade no tempo nas forças (`core/cfd/trajetoria_no_tempo.py`, `execucao/meio_gravado.py`), e o erro que vem do pedaço simulado
   (`core/cfd/erro_da_janela.py`).
4. A tela: a página **No tempo**, o gráfico dos dois monitores, a velocidade em cada instante com uma barra, a média e a oscilação; as linhas dos resultados, os avisos e o relatório.
5. Os valores de início, medidos no tê do débito: 50 D/U que não contam, uma janela de 100 D/U com um instante gravado a cada 0.2, um erro de 3 % nas médias, o Courant em 10 com três voltas, e um máximo de 300 D/U.
6. Uma análise nova no projeto de exemplo, o tê de perna cega curta, e os manuais nas duas línguas.

## O que entrou, por commit

1. `fix(cfd): never give two analyses the same case folder` (`1a43870`): o achado 6 da §46, sozinho.
2. `feat(cfd): simulate a flow that does not settle in time, and carry the sand in it` (`66d99e9`): o domínio, a corrida, a areia nos instantes, os textos nas três línguas, as réguas e a PROVA da catraca.
3. `feat(gui): show the flow in time, instant by instant` (`e70775b`): a página, os gráficos, os desenhos, os resultados e o relatório.
4. `docs(manual): describe the flow in time and the sand in it` (`5b19aa7`): os manuais, a análise nova do projeto de exemplo e as figuras.
5. `docs: record the flow in time of the CFD phase`: este registro.

## As medições

- `arquivos/261224_iscas_tempo.py`: as iscas, uma de cada vez, numa cópia do repositório.
- `arquivos/261224_leituras_roteiro_tempo.py`: os valores do roteiro, da janela principal e com o solver de verdade.
- `arquivos/261224_parada_no_meio.py`: parar no meio da janela, continuar e levar a areia, com o solver de verdade.
- O tê de perna cega curta, a areia nele e o passo no tempo: os números da §46 vêm de contas feitas à parte, com o código desta etapa.

## Os números, como os portões imprimem

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/suite_tempo
SUITE: PASS passed=2403 failed=0 errors=0 skipped=2 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 166 vigiados · 0 mudados · 0 novos · 0 retirados · referência 684 linhas de número
$ python scripts/censo_debitos.py
abertos = 4 (A:0 B:0 C:1 D:0 E:0 F:3) | fechados = 28 | sem data de medição = 0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
```

No Windows, no computador do dono, antes de entregar (uma cópia do repositório em `arquivos\prova_tempo`, com os arquivos do commit `5b19aa7`; o repositório dele não se tocou):

```
CATRACA: registrada PLATAFORMA — versão 2 · sistema win32 · 166 vigiados · referência 684 linhas de número
SUITE: PASS passed=2393 failed=0 errors=0 skipped=12 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
```

- As réguas com o solver de verdade rodaram nos dois, com a v2606.
- O tê do projeto de exemplo (49728 células), da janela principal e com o solver de verdade. O permanente chega às 3000 iterações sem assentar. No tempo, as médias assentam em 150 D/U nos dois computadores:

  | | Windows, 10 processos | Linux, 4 processos |
  |---|---:|---:|
  | a simulação no tempo | 28 min | 23 min |
  | queda de pressão média [Pa] | 63481.3 ± 2.27 % | 64194.9 ± 2.61 % |
  | tensão média no alvo [Pa] | 181.75 ± 1.22 % | 182.61 ± 1.31 % |
  | a areia | 23 min | 17 min |
  | partículas | 200000 | 150000 |
  | pico [mm/ton] | 0.0159 ± 3.84 % | 0.0143 ± 4.73 % |
  | o erro dele entre os pedaços da janela | 7.01 % | 6.53 % |
  | contra o modelo empírico | 3.62 | 3.25 |

  Os dois balanços não são o mesmo, instante a instante: as médias concordam dentro do erro delas, e os picos, dentro do erro que vem da janela. Os valores que o roteiro pede saem daqui.
- A parada no meio da janela, no Windows, com o solver de verdade (`arquivos/261224_parada_no_meio.py`, uma janela curta): parado aos 3.6 D/U, o solver acabou em 8.9 s, com 19 instantes seguidos no disco; a corrida continuou deles, os
  monitores ficaram sem buraco nem repetição na emenda, e a areia leu os instantes de antes e de depois dela.

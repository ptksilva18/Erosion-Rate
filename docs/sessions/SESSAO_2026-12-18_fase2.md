# Sessão — 2026-12-18 · a fase 2 da janela principal: a abertura de choke e os ensaios de validação

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

No cartão da próxima fase do plano da janela principal: «Fase 2: choke e validação». No cartão dos medidos:
«Sim, medido = E'/M_p exato» (D-2026-12-18-3). Commits só locais; o push é dele, depois do roteiro.

## Os números (cada um com o comando e a saída)

As saídas inteiras ficam em `arquivos/vigia/` e `arquivos/261218_*.txt` (fora do git).

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=150 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 51 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 16 (A:0 B:0 C:4 D:0 E:4 F:8) | fechados = 4 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/fase2_coleta
COLETA: 229 nós → arquivos/vigia/fase2_coleta/coleta.txt
$ python scripts/roda_suite.py completo --saida arquivos/vigia/fase2_completo
SUITE: PASS passed=229 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=5.0s
```

- A base: 211 nós (o fim da fase 1). Agora 229: 6 réguas novas do choke no domínio, 9 pela tela, 2 da validação no
  domínio e 1 pela tela.
- A catraca: `registrar --prova` duas vezes (o `choke_abertura.py` mudado; o `validacao.py` novo), a referência
  igual; com `CATRACA_PLATAFORMA=win32`, `PLATAFORMA PENDENTE` — o dono registra no PC dele (o roteiro, §1).
- O acervo: `check_fixture_archive.py --registrar` DEPOIS da D-2026-12-18-3.
- O censo fecha contra o anterior: 14 + 4 nascidos − 2 fechados = 16 (`docs/MAPA_DEBITOS.md`).
- Os commits intermediários numa worktree limpa: `SUITE: PASS passed=217`, `226` e `228`, catraca OK em cada um.
- `MODEL_VERSION` continua 2: nenhum número de erosão mudou.

## O que entrou

- `core/dnv/choke_abertura.py` — `calcular` (bara, a carga em g/s, kg/s ou ton/ano convertida para g/s), `celula`
  e o resultado `Abertura`. `gui/dialogs/choke.py` — a janela no menu Tools, com a tabela de orientação e a célula
  usada em destaque.
- `tests/baselines/fixture/casos_dnv.json` — os medidos dos ensaios (D-2026-12-18-3). `core/dnv/validacao.py` — o
  programa, o medido e o cálculo impresso de cada um dos 17 ensaios. `gui/graficos/validacao.py` — a paridade
  log-log com o fator 2, o 4.º gráfico da aba Charts, sem caso.
- `idiomas/` — os textos nas três línguas, sem o nome da norma, sem número de tabela, sem marca comercial.
- As réguas e quatro iscas (BUGS.md §7.5).

## O achado (BUGS.md §7.3)

Com o medido exato, 13 dos 17 ensaios ficam dentro do fator 2; o próprio cálculo impresso da norma sai do fator 2
em E-2, E-3 e E-4 caso 7, porque a norma divide pelo E'' arredondado. É o resultado mostrado como está; a leitura
do «±2» como fator 2 foi confirmada pelo dono («sim», 12:41 UTC) e o débito `VALIDACAO-FATOR2-LEITURA` fechou
(censo: `abertos = 15 (A:0 B:0 C:4 D:0 E:3 F:8) | fechados = 5`).

## A conferência pela tela

`arquivos/261218_confere_roteiro_fase2.py` faz os gestos do roteiro na janela principal real (offscreen) e imprime os
textos (`arquivos/261218_confere_roteiro_fase2.txt`); o roteiro foi escrito dessa saída. As capturas:
`arquivos/261218_choke.png`, `arquivos/261218_validacao.png`, `arquivos/261218_validacao_janela.png`. A primeira
captura de cada uma mostrou um defeito de tela (a tabela de orientação cortada; a legenda sobre os pontos),
consertado antes do commit (BUGS.md §7.2).

## Os ajustes da primeira tentativa do dono (BUGS.md §8)

A primeira tentativa rodou no 0a88abd (o merge recusou por causa do roteiro solto em `docs\sessions\`). Nos
prints o dono marcou «proporção da janela na largura, diminuir» e «largura do combobox». Consertados num commit
`fix(gui)`: `CaixaEscolha` e `RolagemVertical` (fecha `GRAF-ESCOLHA-CORTADA`) e a regra C″ (D-2026-12-18-4).

```
SUITE: PASS passed=234 failed=0 errors=0 skipped=0 (arquivos/vigia/ajustes_completo)
CATRACA: OK — versão código 2 · registrada 2 · 51 vigiados · 0 mudados · 0 novos · 0 retirados
VARREDURA: LIMPA arquivos=150 achados=0
abertos = 14 (A:0 B:0 C:3 D:0 E:3 F:8) | fechados = 6 | sem data de medição = 0
```

O censo fecha: 15 − 1 fechado = 14.

## A «Input varied» no Windows (BUGS.md §9)

O roteiro inteiro deu OK no PC do dono, mas um print depois dele mostrou a «Input varied» na largura da lista
vazia, num caso da galeria de choke em black oil. Não reproduzido no Linux; consertado sem depender da causa
(a caixa mede a própria largura), commit `fix(gui): combo boxes measure their own width from the current items`.
`SUITE: PASS passed=236 failed=0` (`arquivos/vigia/campo_completo`), catraca OK, varredura LIMPA.

Depois o dono publicou (`809b103`) e a busca no GitHub mostrou a causa real: o `main` publicado é `a18cf38` + a
catraca win32 + o RESULTADO — os ajustes da §8 nunca entraram no PC dele, e o print é o código antigo. Os 4
commits (§8 e §9) foram reaplicados por cima de `809b103` (cherry-pick, sem conflito):
`SUITE: PASS passed=236 failed=0` (`arquivos/vigia/rebase809`), catraca OK no Linux. Roteiro:
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-18_entrada.md` (fast-forward, pacote de nome novo, as Partes C1–C3).

## O que fica aberto

- A referência do Windows (o dono, roteiro §1) e o RESULTADO do roteiro (Partes A, B e C) antes do push.
- Os débitos novos ainda abertos: `JANELA-FASES-3-A-5`, `CHOKE-PARAMETROS-PROJETO`, `AVISOS-ARREDONDAM`.

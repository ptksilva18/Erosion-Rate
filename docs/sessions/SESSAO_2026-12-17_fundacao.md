# Sessão de fundação — 2026-12-17

## Os números da fundação (cada um com o comando e a saída — `exit 0` não é evidência)

As linhas vão como o portão as imprimiu, num bloco de código (uma linha cada; as saídas inteiras ficam em
`arquivos/fundacao/`, fora do git).

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=56 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 0 de 0 íntegros · 0 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 1 · registrada 1 · 4 vigiados · 0 mudados · 0 novos · 0 retirados · referência 0 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 0 (A:0 B:0 C:0 D:0 E:0 F:0) | fechados = 0 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/coleta_fundacao
COLETA: 18 nós → arquivos/vigia/coleta_fundacao/coleta.txt
$ python scripts/roda_suite.py completo --saida arquivos/vigia/fundacao
SUITE: PASS passed=18 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=1.0s
```

## O que já existia na pasta (nada foi sobrescrito)

A pasta estava vazia.

## As notas de W5

1. A fundação rodou num contêiner Linux (Python 3.13, PyQt6 6.12.1, *offscreen*), não no PC do dono. `RAIZ` foi
   gravada como `E:\Erosion Rate`, a pasta de destino pedida; os blocos PowerShell do roteiro e do handoff são para
   o Windows do dono. Sem PowerShell no contêiner, o ensaio do push gate (ETAPA 8) não rodou aqui.
2. O contêiner não tinha as bibliotecas de sistema do Qt (`libEGL.so.1` e afins): instaladas por `apt-get`
   (`libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3 libglib2.0-0`). É ambiente, não código.
3. A 1.ª corrida da suíte deu `passed=17 failed=1` (`test_geometria_volta`: 800 ≠ 900) porque o shell da sessão
   exportou `QT_QPA_PLATFORM=offscreen`, e o `conftest.py` respeita quem já definiu a variável — a tela caiu na
   padrão do offscreen (800 px de largura) em vez da declarada (1920 × 1040). Erro do operador, não do código:
   a variável foi retirada e a corrida acima é a com a tela declarada. Nada no código nem nas réguas mudou.
4. O dono não estava presente para as perguntas: o nome veio do pedido («Erosion Rate»); o propósito e o oráculo
   foram tirados do pedido e da norma que ele indicou (DNV-RP-O501: os casos medidos do Apêndice E e o exemplo de
   cálculo da secção 4.7).
5. A `RAIZ` tem um espaço (`E:\Erosion Rate`): os blocos `Set-Location E:\Erosion Rate` do roteiro e do handoff
   falham no PowerShell sem aspas. Nada fica vermelho na suíte; a correção (`Set-Location 'E:\Erosion Rate'`) vai
   para a 1.ª frente, não para a fundação (NÃO FAZER 9).

## O commit

`chore: lay the project foundation (memory, gates, main window)` — LOCAL (o hash e o da árvore ficam no `git log` e
no relatório da fundação: um commit não carrega o próprio hash). O push é do dono, DEPOIS do RESULTADO do roteiro
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-17_fundacao.md`, pelo `scripts/push_gate.ps1`.

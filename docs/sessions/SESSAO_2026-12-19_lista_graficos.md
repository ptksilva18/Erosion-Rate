# Sessão — 2026-12-19 · a caixa Chart só com os gráficos que valem para a seleção

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

O roteiro dos gráficos do riser voltou todo OK (as leituras 1 e 2 da D-2026-12-19-2 marcadas; o item 3, o que o
controle de casas decimais deve cobrir, marcado sem o texto pedido). Com o print de «Route: loss per component» em
branco e o riser selecionado, na letra (11:12 UTC): «único que não fez». A leitura seguida está na D-2026-12-19-3:
a caixa Chart lista só o que funciona com a seleção. O RESULTADO dele é o primeiro commit, byte a byte.

## Os números

R4: a árvore no início, `7494d48a616692c8fe8eca74cacdcfe2ce9e9116` (`83419e5`).

```
$ python scripts/roda_suite.py nos --saida arquivos/vigia/g5_gui1 -- (riser, gráficos, rota, línguas da tela)
SUITE: PASS passed=34 failed=0 errors=0 skipped=0
$ (a isca: a rota de volta na lista do riser)  → SUITE: FAIL passed=20 failed=2 (os dois testes de catenária)
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 63 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/g5_completo2
SUITE: PASS passed=414 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=22.1s
$ python arquivos/261219_captura_lista_riser.py
com o riser: ['Riser: radius of curvature along the riser', 'Riser: annual loss along the riser',
'Sensitivity to one input', 'Accumulated loss and life', 'Impact angle function F(α)', 'Validation tests'];
a validação: 13 of 17 tests within a factor of 2 … (0.4249190107016897 to 2.121796028484691); depois do Edit
inputs (raio local) e de um Recalculate, a Charts continua na validação
```

A varredura, o acervo, o censo e a coleta, com os documentos desta sessão, ficam no fim. No Windows: a catraca
`PLATAFORMA PENDENTE` (o `83419e5` não tem o win32), o registro `--plataforma` do dono, depois `passed=412` e
`skipped=2`.

O fim, com os documentos desta sessão:

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=210 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/censo_debitos.py
abertos = 13 (A:0 B:0 C:2 D:0 E:4 F:7) | fechados = 8 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/g5_coleta
COLETA: 414 nós
```

O RESULTADO do dono no primeiro commit: sha256 fdba50ba…1adc, o mesmo do anexo.

## O que se fez (o detalhe em BUGS.md §16)

1. `POR_SELECAO` e `_preencher_tipos` em `gui/graficos/painel.py`; `DO_RISER` saiu (a lista do riser serve).
2. As réguas da lista nas três seleções, cada gráfico da lista do riser desenhando, a largura nas três línguas.
3. A D-2026-12-19-3 (três leituras W5) e a confirmação das leituras 1 e 2 da D-2026-12-19-2.
4. Um desvio da regra de edição: o título do §0 do roteiro (`4 commits` → `3 commits`) foi trocado com `sed -i` em
   vez da ferramenta de edição; conferido pelo `grep` logo depois (só aquela linha mudou, o diff do commit de docs
   mostra).

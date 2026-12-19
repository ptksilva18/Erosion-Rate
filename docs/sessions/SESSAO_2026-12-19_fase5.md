# Sessão — 2026-12-19 · a fase 5: as casas decimais da tela e a vista 3D da rota e do riser

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

Depois do push da fase 4, dos gráficos do riser e da lista por seleção (GitHub `51c69b5`, 11:35 UTC), na letra
(11:37 UTC): «VAMOS PARA FASE 5». O plano da janela principal (https://claude.ai/artifact/EU866ha4C2nqaKHsYTWEsu):
a vista 3D com pyqtgraph.opengl da rota e do riser, os tubos coloridos pela perda, girar e aproximar, a mesma
geometria das fases 3 e 4. Junto, o pedido do roteiro da fase 4: «controle de casas decimais, 3 fica bom para tudo».
O alcance das casas foi proposto num cartão; a escolha do dono (11:37 UTC): **«Tela toda; exato na dica e Copy»**
(D-2026-12-19-4). As leituras da vista 3D estão na D-2026-12-19-5 (W5, a confirmar no roteiro).

## Os números

R4: a árvore no início, `c10e0b28e0f1dc939c728f1d4b37f18c6a263edb` (`51c69b5`).

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f5_base
414 passed
--- as casas decimais (BUGS.md §17) ---
$ (isca 1: a notação científica desligada em formatar)        → 4 failed, 28 passed
$ (isca 2: o exato da célula igual ao texto da tela, completo) → 10 failed, 436 passed
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f5_casas_final
446 passed                                                       (commit 3e35438)
--- a geometria e a vista 3D (BUGS.md §18) ---
$ (isca 1: o sinal de t na mitra)                              → 3 failed, 20 passed
$ (isca 2: a cor da peça tirada do item seguinte)              → 2 failed, 4 passed
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f5_3d_1
1 failed, 468 passed   (a catraca: os dois módulos novos do domínio, PROVA a registrar)
$ python scripts/catraca.py registrar --prova                  (a referência IDÊNTICA, 65 vigiados)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f5_3d_final
469 passed                                                       (commits ba2c349, 2410bbe)
$ (ba2c349 numa cópia limpa: 463 passam, a catraca OK)
--- os achados das capturas da janela principal real (BUGS.md §18 e–h) ---
$ python scripts/roda_suite.py nos --saida arquivos/vigia/f5_pilha_antes -- tests/unit/test_vista3d.py::test_rota_em_3d_pela_janela
SUITE: FAIL passed=0 failed=1   (a dica da pilha 1045 × 160 contra a da vista 3D 318 × 45: a régua cai antes do conserto)
$ (isca 3: a dica do QStackedWidget e o ramo do tamanho novo desligado) → SUITE: FAIL passed=5 failed=2
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 65 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f5_ajustes_captura
SUITE: PASS passed=470 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=31.7s
                                                                 (commit c9c16aa)
```

As capturas (`arquivos/261219_captura_fase5.py`, a janela principal real a 1500 × 1000 sob Xvfb com o OpenGL por
software, os passos do roteiro; em `arquivos/telas/fase5/`) leram os números do roteiro e foram OLHADAS: a rota da
fase 3 com a erosão como abre (o D desenhado `0.1`, o total `25.75`), o riser da fase 4 pela catenária com o raio
local (o diâmetro externo `0.136` = 0.1 + 2 × 18 mm; `4.648253580496536e-06` no ponto 25) e por pontos
(`0.0006853582061087505` no ponto 2, D `0.1` sem camadas); as casas 3, 0 e todos os dígitos na Results.

No Windows: a catraca `PLATAFORMA PENDENTE` (os módulos novos do domínio; o `51c69b5` não tem o win32 deles), o
registro `--plataforma` do dono, depois `passed=468` e `skipped=2`.

O fim, com os documentos desta sessão:

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=223 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/censo_debitos.py
abertos = 13 (A:0 B:0 C:2 D:1 E:4 F:6) | fechados = 9 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/f5_coleta
COLETA: 470 nós
```

O censo fecha contra o da sessão anterior (`abertos = 13 … fechados = 8`): + 1 nascido (`REGUA-IMAGEM-3D`) − 1
fechado (`JANELA-FASES-3-A-5`) = 13 abertos, 9 fechados.

## O que se fez

1. As casas decimais (BUGS.md §17, D-2026-12-19-4): `idiomas/numeros.py`, `Tradutor(lingua, casas)`,
   `gui/widgets/celulas.py`, View → Decimal places; a tela toda com as casas, o exato na dica, no Copy e no Export.
2. A geometria 3D no domínio (BUGS.md §18): `core/geometria/malha3d.py` e `core/geometria/cena3d.py`, refeitos à mão
   na régua a 1e-12.
3. A vista 3D na aba Model (BUGS.md §18): `gui/vista3d/vista3d.py`, a caixa de desenho da rota e do riser.
4. Os quatro achados das capturas da janela real, consertados antes da entrega (BUGS.md §18 e–h): a legenda e as
   notas fora da tela no 3D, os textos sobre as marcas, os eixos cortados, o ajuste no tamanho velho.
5. O débito `JANELA-FASES-3-A-5` fecha (as cinco fases do plano entregues); entra `REGUA-IMAGEM-3D` (D: a imagem do
   OpenGL não se confere na régua offscreen, só os dados; as capturas e o roteiro no Windows cobrem).
6. Visto e não mexido: no Properties do riser, a 1500 px, os rótulos longos empurram os valores para a direita
   (alcançados pela barra horizontal; a regra do BUGS.md §12).

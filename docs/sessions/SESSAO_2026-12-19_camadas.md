# Sessão — 2026-12-19 · a seção do riser pela especificação do duto flexível, os parâmetros da aba Charts e o zoom do desenho 2D

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

Depois do push da fase 5 (GitHub `82b426a`, 14:06 UTC), as respostas do dono às perguntas abertas (17:15 UTC): a
linha anular não leva areia; o Properties «por hora, está bom»; a especificação do duto flexível «já está lá». Com a
cópia (17:19 UTC): «é a que eu tenho, pode usar essa mesmo, as revisões não apresentam grandes alterações»; o CSV de
pontos: «deixa como está por hora». Às 17:22 UTC: «anular fazemos igual produção, é uma linha como a outra, o que eu
fizer no produção tb configura anular, correto? 2 e 3» — (2) a especificação nas camadas da seção do riser, (3) os
débitos do plano `GRAF-PARAMETROS-PROJETO` e `DES-ZOOM-REDIMENSIONAR`. No cartão «Como a API 17B entra nas camadas
da seção do riser?», a escolha (17:23 UTC): **«Nomes, família e conferência»** (D-2026-12-19-6). As leituras das
três frentes estão nas D-2026-12-19-6, -7 e -8 (W5, a confirmar no roteiro, Parte F).

A fonte: a cópia do dono (5.ª edição, maio de 2014; 278 páginas, DIGITALIZADA, sem camada de texto) foi copiada para
`arquivos/fontes/` (fora do git) e lida nas páginas renderizadas: a Tabela 1 (pp. 22–23), a Tabela 2 com as notas
(p. 26), a 4.3.4 (p. 21) e a Figura 6 b) (p. 24); a página do PDF = a impressa + 8. A marca d'água da cópia diz que
ela é licenciada a uma pessoa e proíbe nova reprodução: nada dela entra no repositório (o dono foi avisado).

## Os números

R4: a árvore no início, `4e43df313664f11eb5f0abecaef8b6ae14cc026e` (`82b426a`).

```
--- a seção pela especificação (BUGS.md §20) ---
$ python scripts/roda_suite.py nos --saida arquivos/vigia/camadas1 -- (as réguas do riser e dos idiomas)
1 failed, 88 passed      (a régua nova da família: o nome do projeto «familia» contado duas vezes; o nome trocado)
$ python scripts/roda_suite.py nos --saida arquivos/vigia/camadas2 -- tests/unit/test_secao_flexivel.py
25 passed
$ (isca 1: a regra «última» com min(b))                        → 2 failed, 23 passed   (camadas_isca)
$ (isca 2, 1.ª vez: resizeColumnsToContents de volta)          → 1 passed — a régua NÃO pegava (camadas_isca2)
$ (a régua passa às mesmas 9 linhas; isca 2, 2.ª vez)          → 1 failed (468 < 987 px)  (camadas_isca3)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/camadas_completo
1 failed, 495 passed     (a catraca: PROVA a registrar, como devia)
$ python scripts/catraca.py registrar --prova                  (a referência IDÊNTICA)
$ python scripts/roda_suite.py nos --saida arquivos/vigia/camadas_catraca -- tests/unit/test_portoes.py
5 passed                                                         (commit 42d9f94)
--- os parâmetros da aba Charts (BUGS.md §21) ---
$ python scripts/roda_suite.py nos --saida arquivos/vigia/graf1 -- …
2 failed, 73 passed      (as duas réguas da tela de test_parametros_graficos: a outra análise com os pontos, a
                          espessura e o horizonte que ficaram da anterior — 30/0.5/400.0 na tela)
$ python scripts/roda_suite.py nos --saida arquivos/vigia/graf2 -- …
27 passed
$ (isca 3: _aplicar desligado em definir_caso)                 → 2 failed, 2 passed    (graf_isca)
$ python scripts/catraca.py registrar --prova                  (core/analises.py e o módulo novo; IDÊNTICA)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/graf_completo
500 passed                                                       (commit 91a01d4)
--- o zoom do desenho 2D (BUGS.md §22) ---
$ python scripts/roda_suite.py nos --saida arquivos/vigia/zoom1 -- tests/unit/test_zoom_desenho.py
5 passed
$ (isca 4: o ajuste em todo tamanho novo)                      → 3 failed, 2 passed    (zoom_isca)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/zoom_completo
SUITE: PASS passed=505 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=22.6s
                                                                 (commit ff27cca)
```

Fora da regra, dito no BUGS.md §22: uma corrida do `pytest -s` solto, só para ler os números impressos das réguas
do zoom; ela não vale como portão.

As capturas da janela principal real (Xvfb, 1500 × 1000; `arquivos/261219_captura_camadas.py` em
`arquivos/telas/camadas/` e `arquivos/261219_leituras_roteiro_camadas.py` em `arquivos/telas/roteiro_camadas/`)
foram OLHADAS e acharam três coisas, consertadas antes da entrega (BUGS.md §20 a–c): o botão ao lado da família
alargava a página em português; «1 tensile armour layers»; a coluna da unidade da legenda estreita num riser novo
aberto na seção (DE ANTES, desde `85d7d20`). O script das leituras fez os passos do roteiro e leu os textos que ele
manda conferir: a pilha da III (6 camadas sem espessura), `0.002 mm/year` com `No warnings.`, `Outer diameter … |
0.172 | m`, os 1, 2 e 3 avisos ao trocar a família, a camada 5 e a ordem; os parâmetros da Erosion 1 depois de
selecionar o riser, recalcular, gravar e abrir (o arquivo com `"graficos": {campo v_gs, inicio 1.0, fim 30.0, n 30,
saida e_ly_mm_ano, espessura_mm 5.0, horizonte_anos 30.0}` e o riser sem a chave); o zoom 0.2642 → 0.4018 pela roda,
igual e com o MESMO ponto no centro depois da janela menor, e o «Fit view» que volta ao ajuste.

No Windows: a catraca `PLATAFORMA PENDENTE` (o domínio mudou; o `82b426a` não tem o win32 dos módulos novos), o
registro `--plataforma` do dono, depois `passed=503` e `skipped=2`.

O fim, com os documentos desta sessão:

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=233 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 67 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 10 (A:0 B:0 C:1 D:1 E:3 F:5) | fechados = 12 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/camadas_coleta
COLETA: 505 nós
```

O censo fecha contra o da sessão anterior (`abertos = 13 … fechados = 9`): − 3 fechados (`FLEX-ESPECIFICACAO`,
`GRAF-PARAMETROS-PROJETO`, `DES-ZOOM-REDIMENSIONAR`) = 10 abertos, 12 fechados.

## O que se fez

1. A seção do riser pela especificação (BUGS.md §20, D-2026-12-19-6): `core/geometria/secao_flexivel.py`, os 11
   tipos e a família em `core/geometria/riser.py`, os avisos por último em `core/dnv/riser.py`, a caixa da família e
   o botão **Fill typical layers** em `gui/dialogs/riser.py`, a família no Properties e na legenda, os nomes nas três
   línguas; a legenda da seção que estica de novo (de antes).
2. Os parâmetros da aba Charts (BUGS.md §21, D-2026-12-19-7): `core/parametros_graficos.py`, `Analise.graficos`, o
   painel que guarda o gesto e aplica os guardados por cima dos iniciais.
3. O zoom do desenho 2D (BUGS.md §22, D-2026-12-19-8): `VistaDesenho.ajustada`.
4. A pergunta da linha anular respondida ao dono (igual à de produção: as mesmas regras, dados separados; sem areia,
   a perda é 0.0) — nada mudou no código.
5. Visto e não mexido: o Properties do riser com os valores à direita (o dono: «por hora, está bom»).

## O complemento: o print do dono no meio do roteiro (BUGS.md §23)

O dono, rodando o roteiro (18:28 UTC), na letra: «2D quando cria não acompanha a tabela com os resultados, olha o
3D, deveria ficar igual ao 3d», com o print do perfil sem a legenda e as notas e o da vista 3D com elas.
Reproduzido na janela maximizada a 2560 × 1400 (`arquivos/261219_depura_perfil_legenda.py`, as capturas em
`arquivos/telas/depura_perfil/` e `…_depois/`), também no `82b426a` (DE ANTES, da fase 5). A causa e o conserto no
BUGS.md §23.

```
$ (o depura no 82b426a e no c182b64)        → de volta do 3D: a aba 1430 px numa área de 815, a legenda em y 1094
$ python scripts/roda_suite.py nos --saida arquivos/vigia/perfil1 -- tests/unit/test_vista3d.py tests/unit/test_zoom_desenho.py tests/unit/test_janela_riser.py
SUITE: PASS passed=20
$ (isca 5: a dica do Qt de volta)           → SUITE: FAIL passed=0 failed=1   (QSize(1440, 780) contra QSize(240, 160))
$ (o depura com o conserto)                 → a aba 815 px em todos os passos, a legenda à vista
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 67 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/perfil_completo
SUITE: PASS passed=506 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=22.1s
                                                                 (commit 38b7f5f)
```

O complemento vai num pacote próprio (`erosion-rate-2026-12-19-camadas-perfil.bundle`, de `c182b64`) com o roteiro
`docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-19_camadas_perfil.md`, por `cherry-pick` por cima do que o dono já fez.

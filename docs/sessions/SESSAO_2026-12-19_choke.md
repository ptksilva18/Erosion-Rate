# Sessão — 2026-12-19 · a abertura mínima de choke nas abas Model e Charts

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

Às 19:13 UTC, na letra: «estamos com problemas no chocke, quando rodamos a análise de erosão, tudo certo, o desenho
está ok, quando aplicamos a análise de choque, o desenho some, não consigo plotar gráficos etc.. não temos o desenho
2D ou 3D do choke, pode ser por isso. fazemos juntos com o CFD». O conserto foi posto na F5 do plano do CFD; às
19:24 UTC: «lembrando que o problema do choke e agora, om o que temos já registrado no pc e no git, isométrico ik,
testei, ok, esse era só para mim mesmo» — agora, sobre o publicado (GitHub `ddbb6f8`, o mesmo do PC dele), com o
commit local `0fb3938` (as confirmações das camadas) que ele não tinha aplicado. As leituras do programa estão na
D-2026-12-19-9 (W5, a confirmar no roteiro, Parte F).

A fonte: a Figura 4-8 lida na página RENDERIZADA do PDF (p. 45 do arquivo): as linhas da carga (< 0.01, 0.01–0.1,
0.1–1+ g/s), as colunas da V_c (0–50, 50–100, 100–200, 200–400 m/s) e a equação da V_c; a leitura 8 da
D-2026-12-17-2 (fechado embaixo, aberto em cima, a última faixa [200, 400]) vale para os degraus.

## Os números

R4: a árvore no início, `c75ad4556530ce2f4d65f1e4e53b40ea5361343b` (`0fb3938`, por cima do `ddbb6f8`).

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/261219_choke_base
SUITE: PASS passed=506                                   (o ponto de partida)
--- o domínio e a tela (BUGS.md §24) ---
$ python scripts/roda_suite.py nos --saida arquivos/vigia/261219_choke_r1 -- (choke, árvore, idiomas, …)
1 failed, 64 passed      (test_properties_do_choke: ela AFIRMAVA o texto errado; passa a afirmar a vista do choke)
$ python scripts/roda_suite.py nos --saida arquivos/vigia/261219_choke_r2 -- …
66 passed
$ (isca 1: o ramo do choke desligado em main.py)             → 3 failed   gui/main.py 1fa7b1aa…1f13 de volta
$ (isca 2: os degraus pela ponta de cima da faixa)           → 4 failed   core/dnv/choke_graficos.py 7a888b58…edb70
$ (isca 3: o setor anular sem a orientação das faces)        → 5 failed   core/geometria/malha3d.py 046df60e…9040
$ python scripts/catraca.py verificar
CATRACA: PROVA PENDENTE — a referência saiu IDÊNTICA (70 vigiados · 2 mudados · 3 novos)
$ python scripts/roda_suite.py nos --saida arquivos/vigia/261219_choke_r4 -- (as réguas do choke, árvore, idiomas, camadas, janela do choke)
SUITE: PASS passed=51
$ python scripts/catraca.py registrar --prova                 → OK (70 vigiados)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/261219_choke_completo1
SUITE: PASS passed=528
$ (o commit 613b685 sozinho, numa worktree limpa) completo     → SUITE: PASS passed=525; catraca OK
--- as leituras da janela real e as capturas (BUGS.md §24 f, g) ---
$ (a ajuda dos gestos do 3D dizia «the whole line» no choke; isca 4) → 1 failed   gui/desenhos/vista_modelo.py 0268a3d6…8615
$ (a legenda dos gráficos, medida a 100 dpi na janela 1280 × 800: duas colunas 494–510 px numa figura de 505–517 px;
   uma coluna 326–337 px)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/261219_choke_completo2
SUITE: PASS passed=528 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=242 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 70 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/261219_choke_coleta
COLETA: 528 nós
$ python scripts/censo_debitos.py
abertos = 12 (A:0 B:0 C:2 D:1 E:3 F:6) | fechados = 12 | sem data de medição = 0
```

A lista dos nomes proibidos mora no PC do dono (`arquivos/NOMES_PROIBIDOS.txt`): a varredura com ela roda no
`push_gate.ps1` dele.

## O que se fez

- O domínio (`613b685`): a V_c pela queda (o mesmo número ao bit) e a inversa; os degraus da tabela, a curva
  V_c × ΔP e as quedas nas fronteiras (`core/dnv/choke_graficos.py`); o corte esquemático
  (`core/geometria/choke_corte.py`) e a cena 3D cortada (`core/geometria/choke_3d.py`, `malha3d.setor_anular`); os
  textos nas três línguas; a catraca PROVA.
- A tela (`dbf7082`): o ramo do choke em `MainWindow._mostrar_vistas`, o do tipo sem desenho nem gráfico, a Model
  (`mostrar_choke`, `mostrar_sem_desenho`), a Charts (`definir_choke`, `definir_sem_grafico`,
  `gui/graficos/choke.py`).
- Medido e deixado aberto: `DES-EROSAO-ENTRADA-INVALIDA` (a erosão com entradas que não valem diz o mesmo texto
  vazio) e `CHOKE-GEOMETRIA` (as dimensões do choke entram com o CFD, F5 do plano).

## As capturas

`arquivos/261219_captura_choke.py` (a janela principal REAL; Xvfb com OpenGL por software e `MATPLOTLIBRC` no
padrão do matplotlib) e as leituras de texto `arquivos/261219_leituras_roteiro_choke.py` (a saída em
`arquivos/261219_leituras_roteiro_choke.txt`, de onde vêm os textos do roteiro). As capturas finais ficam em
`arquivos/capturas_choke_final/` (em inglês e em português; o caso acima da tabela em inglês).

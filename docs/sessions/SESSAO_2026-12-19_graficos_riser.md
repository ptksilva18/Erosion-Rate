# Sessão — 2026-12-19 · os gráficos de caso no riser (sensibilidade, vida e F(α))

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

O roteiro da fase 4 voltou todo OK (a Parte F com as cinco leituras marcadas; o item «OK → árvore» da Parte A sem
marca, mas o print mostra o Flexible riser 1 «Calculated» debaixo da Erosion 1). Com ele, na letra (10:51 UTC):
«controle de casas decimais, 3 fica bom para tudo, entra na próxima fase junto com a sequencia. nem todos os
gráficos para fase 4 estão prontos ainda, confirmar e fazer». Conferido o plano da janela principal (as peças 10, 11
e 12 da fase 4 estavam na tela) e a aba Charts com o riser selecionado: a sensibilidade, a vida e o F(α) diziam
«No erosion analysis selected». No cartão «Quais gráficos do riser faltam: são os três que hoje dizem 'nenhuma
análise selecionada'?» ele escolheu «Sensibilidade, vida e F(α) no riser» (10:52 UTC). A leitura seguida está na
D-2026-12-19-2. O RESULTADO da fase 4 é o arquivo que ele mandou, byte a byte, no primeiro commit.

## Os números (cada um com o comando e a saída)

As saídas inteiras ficam em `arquivos/vigia/` (fora do git). R4: a árvore no início,
`d4aecd770d40583df84a1e3f518737faa2baca56` (`41cd3df`).

```
$ python arquivos/261219_captura_graficos_riser.py   (M2; a saída em arquivos/capturas_graficos_riser/textos.txt)
MBR de projeto 1.0 m: E_L,y 0.0016660873119324223 · sensibilidade ao MBR de 0.25 a 2.0 (101 pontos):
  0.004373498030925179 a 0.0009364997378860782 · vida até 3.0 mm 1800.6259206910534 anos ·
  α 12.604382648379183°, F(α) 0.7395735262936899
raio local, ponto 25, R 210.1383127306031 m: E_L,y 4.648253580496536e-06 · faixa 52.5346 a 420.2766 ·
  vida até 3.0 mm 645403.6872230051 anos · α 0.8837319826313361°, F(α) 0.04568334009440801
$ python scripts/catraca.py verificar        (antes do registro)
CATRACA: PROVA PENDENTE — a referência saiu IDÊNTICA · 63 vigiados · 1 mudados (core/dnv/riser.py) · 0 novos
$ python scripts/catraca.py registrar --prova
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 63 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/censo_debitos.py
abertos = 13 (A:0 B:0 C:2 D:0 E:4 F:7) | fechados = 8 | sem data de medição = 0
$ python scripts/roda_suite.py completo --saida arquivos/vigia/g4_completo
SUITE: PASS passed=413 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=22.6s
```

A varredura e a coleta, com os documentos da sessão, estão no fim desta página. O censo: 13 + 0 − 0 = 13. No
Windows o esperado é a catraca `PLATAFORMA PENDENTE`, o registro `--plataforma` do dono (63 vigiados) e depois
`passed=411` e `skipped=2`.

A primeira corrida das réguas da tela (`g4_gui1`) deu 77 + 1 falha: `test_ida_e_volta_no_arquivo_recalcular_e_lingua`
— a 1.ª versão deixava o gráfico escolhido também quando o riser vinha sem conta, e o Recalcular de um riser recém
aberto ficava na sensibilidade em vez de abrir no raio. Conserto: o gráfico fica só vindo de um riser CALCULADO
(BUGS.md §15.2); `g4_gui2` PASS 78.

## O que se fez (o detalhe em BUGS.md §15)

1. O domínio: `ResultadoRiser.caso_governante` (o caso do resultado que vale), com a régua ao bit.
2. A tela: `definir_riser` passa esse caso ao painel; a 1.ª linha do texto diz qual caso; o riser sem conta tem o
   texto do riser; o gráfico escolhido fica entre risers calculados; os textos nas três línguas.
3. A captura (`arquivos/261219_captura_graficos_riser.py`, 2560 × 1392 declarada, saídas em
   `arquivos/capturas_graficos_riser/`), olhada antes da entrega: a sensibilidade ao raio com o ponto vermelho no
   raio do ponto 25, a vida e o F(α) com a 1.ª linha do caso; nada sobreposto.
4. A palavra do dono: as cinco leituras da D-2026-12-19-1 CONFIRMADAS; a D-2026-12-19-2 (os três gráficos; as casas
   decimais na fase 5, com a forma a decidir lá).
5. 1 régua nova no domínio e as duas réguas de catenária da tela estendidas; duas iscas, cada uma UMA vez, desfeitas
   por cópia com o sha256 conferido.

## O fim

```
$ python scripts/varredura.py --repositorio        (com os documentos desta sessão)
VARREDURA: LIMPA arquivos=206 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/g4_coleta
COLETA: 413 nós
```

Os commits, sobre `41cd3df`: `docs: record the owner's phase 4 UI run` (o arquivo do dono; sha256 b2f80d83…c1a6, o
mesmo do anexo), `feat(core): governing case of the flexible riser`, `feat(gui): sensitivity, life and F(alpha)
charts for the selected riser`, `docs: record the riser case charts`. O commit do domínio sozinho, numa worktree
limpa (`4db46e7`, importando da própria worktree): a catraca OK e `SUITE: PASS passed=413 failed=0 errors=0
skipped=0` (a régua nova do domínio já conta; as da tela só mudam no commit seguinte).

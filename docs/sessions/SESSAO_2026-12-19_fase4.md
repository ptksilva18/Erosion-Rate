# Sessão — 2026-12-19 · a fase 4: o riser flexível (o perfil, a seção, o raio e a perda ao longo)

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

O roteiro do desenho da rota voltou todo OK (25 «ok»; a Parte E, «[ ok]», confirma os nós que não se arrastam) e o
dono publicou (`4514532`, conferido por fetch: o RESULTADO publicado é byte a byte o que ele mandou). As fases vão
«na ordem»: a 4 é o flexível. No cartão «Qual R do flexível entra no cálculo da erosão ao longo do riser?» ele
escolheu «MBR de projeto; perfil por escolha» (2026-12-19 01:03 UTC). Sobre as colunas do arquivo de pontos: «sem
resposta po hora». A leitura seguida está na D-2026-12-19-1. Commits só locais; o push é do dono, depois do roteiro.

## Os números (cada um com o comando e a saída)

As saídas inteiras ficam em `arquivos/vigia/` (fora do git). R4: a árvore no início,
`5aec6233909cb296c9af739a8daa90e9c776b066` (`4514532`).

```
$ python arquivos/261219_mede_catenaria.py      (M2, antes; a saída em arquivos/261219_mede_catenaria.txt)
5 catenárias (θ 0.001° a 89°): z(X)/h − 1 ≤ 5.3e-13 · R/R_cosh − 1 ≤ 5.8e-15 · Menger/R − 1 ≤ 2.8e-6
(θ = 0.001°: 0.72, a malha não resolve a = 1.7 mm) · círculo R = 7: 7 ± 2.3e-13 · alinhados: ∞
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=202 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK   (com os documentos da sessão)
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar        (antes do registro)
CATRACA: PROVA PENDENTE — a referência saiu IDÊNTICA · 63 vigiados · 2 mudados (core/analises.py,
         core/geometria/primitivas.py) · 6 novos (core/dnv/riser.py, core/geometria/catenaria.py, curvatura.py,
         desenho_riser.py, pontos_csv.py, riser.py)
$ python scripts/catraca.py registrar --prova
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 63 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 13 (A:0 B:0 C:2 D:0 E:4 F:7) | fechados = 8 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/f4_coleta
COLETA: 412 nós
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f4_completo2
SUITE: PASS passed=412 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=20.1s
```

O censo: 12 + 1 nascido (`FLEX-ESPECIFICACAO`, classe E) − 0 = 13. No Windows o esperado é a catraca `PLATAFORMA
PENDENTE`, o registro `--plataforma` do dono (63 vigiados) e depois `passed=410` e `skipped=2`.

A primeira suíte inteira (`f4_completo1`) deu 411 + 1 falha: `test_registro_tem_os_tres_tipos` contava três tipos
no registro — o esperado mudou com o riser; a régua passou a quatro tipos (`test_registro_tem_os_quatro_tipos`).

## O que se fez (o detalhe em BUGS.md §14)

1. O domínio sem Qt: o raio pelos três pontos e o comprimento compensado, a catenária estática pelo arco desde o
   TDP, as entradas do riser (leitura estrita), o CSV de pontos, a conta (o MBR de projeto por padrão; o raio de
   cada ponto só com a caixa), os dois desenhos; o tipo «riser» no registro.
2. A tela: a janela do riser, as tabelas de pontos e de camadas, o perfil e a seção na Model, os dois gráficos na
   Charts, o Properties e a aba Results; os textos nas três línguas.
3. As capturas (`arquivos/261219_captura_riser.py`, 2560 × 1392, saídas em `arquivos/capturas_riser/`), olhadas
   antes da entrega: o TDP e o «R min» um em cima do outro, os nomes das camadas sobrepostos, a janela estreita com a
   barra horizontal depois do Calculate, a legenda com «governing point» sem ponto que governa e «25.0» pontos —
   todos consertados e capturados de novo.
4. A palavra do dono na D-2026-12-18-7 (os nós que não se arrastam: «[ ok]»).
5. 56 réguas novas (`test_riser.py` 50, `test_janela_riser.py` 6); três iscas, cada uma UMA vez, desfeitas por cópia
   com o sha256 conferido.

## O que não se mediu

- O Windows não roda aqui: a largura da janela do riser na tela larga do dono, o CSV gravado pelo PowerShell (com
  a marca BOM, que a leitura ignora) e o último bit dos números da catenária vão ao roteiro.
- O raio de operação com a dinâmica não existe no programa (só por pontos importados de uma análise global); a
  especificação do duto flexível não está no disco (`FLEX-ESPECIFICACAO`).
- Ainda sem resposta do dono: a linha anular leva areia? O que mais no Properties?

## Desvios do método, ditos aqui

- Nenhum arquivo do repositório foi editado pelo shell nesta sessão; as iscas foram desfeitas por `cp` da cópia
  guardada antes (o método).

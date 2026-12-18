# Sessão — 2026-12-18 · a fase 3: a rota de produção e anular com o isométrico

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

«na ordem, outra coisa, olha a msg sobre o tree veiw e tb nas msg que mandei via imagens» (2026-12-18 21:08 UTC):
as fases 3, 4 e 5 do plano da janela principal, na ordem, depois da estrutura das análises (D-2026-12-18-5,
publicada; os ajustes do print dela publicados em `2daa84d`, conferido por fetch). A fase 3 do plano: a rota de
produção e anular, a tabela de nós com a importação de CSV, o isométrico colorido pela E_L,y com a seta do norte e
as cotas de comprimento verdadeiro, as barras por componente; o modelo da curva depende só do R; um estado de
escoamento por linha, sem hidráulica. Commits só locais; o push é do dono, depois do roteiro.

## Os números (cada um com o comando e a saída)

As saídas inteiras ficam em `arquivos/vigia/` (fora do git). R4: a árvore no início, `1d0e7ea537cd43c4f6170e171a0ebf45099a0bc4`
(`2daa84d`).

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=181 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar        (antes do registro)
CATRACA: PROVA PENDENTE — a referência saiu IDÊNTICA; registre: python scripts/catraca.py registrar --prova — versão código 2 · registrada 2 · 56 vigiados · 3 mudados · 4 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/catraca.py registrar --prova
CATRACA: registrada PROVA — versão 2 · sistema linux · 56 vigiados · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 12 (A:0 B:0 C:2 D:0 E:3 F:7) | fechados = 8 | sem data de medição = 0
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/f3_coleta
COLETA: 339 nós → arquivos/vigia/f3_coleta/coleta.txt
$ python scripts/roda_suite.py completo --saida arquivos/vigia/f3_final
SUITE: PASS passed=339 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=10.0s
$ (o commit feat(core) sozinho, numa worktree limpa) python scripts/roda_suite.py completo --saida arquivos/vigia/core
SUITE: PASS passed=331 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=9.6s
```

No Windows o esperado é a catraca `PLATAFORMA PENDENTE` (os 3 mudados e os 4 novos do código vigiado; a referência
é a mesma), o registro `--plataforma` do dono, e depois `passed=337` e `skipped=2`.

## O que se fez (o detalhe em BUGS.md §12)

1. O domínio da rota, sem Qt: os nós e a validação, a deflexão com o zero exato, os comprimentos verdadeiros, os
   itens na ordem do escoamento (`core/geometria/rota.py`); o cálculo de cada item pelo executor da janela de
   erosão (`core/dnv/rota.py`); a projeção isométrica e o desenho (`core/geometria/isometrico.py`, primitivas
   `Tubo`, `Junta`, `Rotulo`); o CSV (`core/geometria/rota_csv.py`).
2. O tipo `rota` no registro, o primeiro com base (uma análise de erosão), e o recálculo que faz antes as de cima.
3. A tela: a janela da rota com a tabela de nós e a importação; o isométrico colorido na Model, a Results por item,
   as barras na Charts, o Properties e o Messages; as três línguas.
4. As capturas da janela principal real, olhadas antes da entrega, mostraram quatro defeitos de tela, consertados:
   o Properties cortava os valores longos (medido: o valor ficava na largura da dica; também nas análises antigas),
   a legenda da Model espremia o desenho, os eixos de referência encavalavam os rótulos, o rótulo do eixo das
   barras passava da borda.
5. As leituras de modelagem que o plano deixou abertas, pelo lado conservador: D-2026-12-18-6, «W5, a confirmar».
6. 45 réguas novas (`test_rota.py` 37, `test_janela_rota.py` 6, Properties 2); duas iscas, cada uma UMA vez,
   desfeitas por cópia com o sha256 conferido.

## O que não se mediu

- O Windows não roda aqui: as larguras da tabela de nós e das molduras do Properties no estilo de lá vão à Parte A
  e D do roteiro.
- A pergunta do plano «a linha anular leva areia?» segue sem resposta do dono: a rota usa a areia da base, e com
  areia zero a tela diz que toda perda é zero.

## Um desvio do método, dito aqui

- Três edições pequenas saíram pelo shell (`python` e `sed -i`) em vez da ferramenta de edição: a chave
  `ui.rota.prop.trecho` nas três línguas, a troca `calculado_rota` → `calculo.resultado.itens` em `gui/main.py` e o
  trecho do Properties da régua da tela. Conferidas pelas réguas e pela suíte inteira; as edições seguintes voltaram
  à ferramenta.

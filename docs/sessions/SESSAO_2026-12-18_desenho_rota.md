# Sessão — 2026-12-18 · o desenho da rota: a entrada e a saída, e os textos e as cotas que se arrastam

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

No fim do RESULTADO da fase 3 (todo OK no Windows, 337 + 2 puladas; publicado em `60ce545`, conferido por fetch):
«Ficou bom, mas é preciso definir entrada e saída da tubulação, além disso, ser possível arrastar com mouse, alterar
posição dos textos, dimensões de forma bem dinamica, mas sempre atrelado ao ponto para não ficar bagunçado.» No
cartão de decisão: «Ajustes antes da fase 4» (2026-12-18 23:49 UTC). A leitura proposta e seguida está na
D-2026-12-18-7. Commits só locais; o push é do dono, depois do roteiro.

## Os números (cada um com o comando e a saída)

As saídas inteiras ficam em `arquivos/vigia/` (fora do git). R4: a árvore no início,
`fc3d945ed78da63e09dbe34ecabb4451368ca588` (`60ce545`).

```
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=187 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/catraca.py verificar        (antes do registro)
CATRACA: PROVA PENDENTE — a referência saiu IDÊNTICA · 57 vigiados · 3 mudados (core/analises.py,
         core/geometria/isometrico.py, core/geometria/primitivas.py) · 1 novo (core/geometria/arranjo.py)
$ python scripts/catraca.py registrar --prova
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 57 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux (canônico linux) · referência 684 linhas de número (tests/baselines/gates/catraca_referencia.txt)
$ python scripts/censo_debitos.py
abertos = 12 (A:0 B:0 C:2 D:0 E:3 F:7) | fechados = 8 | sem data de medição = 0
$ python scripts/roda_suite.py completo --saida arquivos/vigia/arr_completo
SUITE: PASS passed=356 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=11.6s
```

O censo não muda (nenhum débito abriu nem fechou). No Windows o esperado é a catraca `PLATAFORMA PENDENTE` (os 3
mudados e o 1 novo do código vigiado; a referência é a mesma), o registro `--plataforma` do dono (57 vigiados) e
depois `passed=354` e `skipped=2`.

## O que se fez (o detalhe em BUGS.md §13)

1. A entrada e a saída: «1 (inlet)» e «N (outlet)» no isométrico, uma seta no começo do primeiro tubo e outra no
   fim do último; **Reverse flow** na tabela de nós.
2. O arranjo no domínio, sem Qt (`core/geometria/arranjo.py`): a leitura estrita e a normalização; o nome (`ident`)
   de cada texto e cota arrastável nas primitivas; o arranjo na análise (`Analise.desenho`), fora das entradas.
3. A tela: `TextoMovel` e `CotaMovel` em `gui/desenhos/cena.py`, a gravação do arranjo ao soltar (o * no título, o
   estado Calculated intacto), **Reset layout**, a nota na legenda; o arraste do fundo que não movia a vista com o
   desenho ajustado (achado aqui, consertado com `ESPACO_ARRASTE`).
4. As capturas da janela principal real (`arquivos/261218_captura_arranjo.py`, saídas em
   `arquivos/capturas_arranjo/`), olhadas antes da entrega: o texto «1 (inlet)» cobria o círculo do nó — o texto
   nasce agora 5 px ao lado (`FOLGA_TEXTO_PX`).
5. A palavra do dono na D-2026-12-18-6 (as sete «Confirmo») e o RESULTADO da fase 3 com as marcas dele (o publicado
   saiu limpo).
6. 17 réguas novas (`test_rota.py` +11, `test_janela_rota_arranjo.py` 6, estas com o mouse de verdade); duas iscas,
   cada uma UMA vez, desfeitas por cópia com o sha256 conferido.

## O que não se mediu

- O Windows não roda aqui: o arraste com o mouse do dono, a espessura da linha tracejada e a folga do texto no
  estilo de lá vão ao roteiro.
- A pergunta «a linha anular leva areia?» segue sem resposta; a leitura «os nós não se arrastam» é W5 e vai ao
  roteiro.

## Desvios do método, ditos aqui

- O RESULTADO marcado da fase 3 entrou por `cp` do anexo do dono (a cópia fiel de um arquivo dele), não pela
  ferramenta de edição.
- Na fase 3 (antes desta sessão) três edições saíram pelo shell; já declaradas em `SESSAO_2026-12-18_fase3.md`.
  Nesta sessão os arquivos do repositório foram editados pela ferramenta de edição.

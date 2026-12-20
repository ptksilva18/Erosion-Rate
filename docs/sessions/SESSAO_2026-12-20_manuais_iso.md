# Sessão 2026-12-20 — os manuais em português na organização ISO (D-2026-12-20-2) e as linhas do SVG exportado (BUGS.md §27)

## O ponto de partida

O dono publicou `84ee49d` (11:21 UTC). Às 17:48 UTC mandou 5 imagens do Word e do PDF dos manuais e o `log.txt` da
corrida `roteiro_manuais`: «a do choke saiu sem o azul da %, essa era a intenção mesmo? A da linha está com tudo
trepado em cima do outro as informações, pode fazer um geral e ter imagens detalhadas menores, ok? As imagens das
linhas nem aparecem, ex, pg 24 / manual técnico: podemos fazer estilo mapa mental, mandei a imag, ficou um pouco
bagunçado». O `log.txt` termina em `2 failed, 555 passed, 2 skipped in 33.15s` (a dúvida da §26 fechada: a corrida
do roteiro também caiu).

## As linhas que sumiam (BUGS.md §27)

`arquivos/261220_mede_traco_svg.py` (`.txt`): nos 13 SVG da etapa 1, a espessura que o Word e o rsvg desenham é
W × s (o `vector-effect="non-scaling-stroke"` ignorado): o perfil do riser s = 0.000634, o isométrico 0.0344, o corte
do choke 0.0955, a seção do flexível 0.431, os componentes de 2.39 a 2.90. O conserto, `gui/desenhos/svg_traco.py`
(`fixar_tracos`, W/s escrito em cada elemento, a matriz com giro recusada), chamado por `VistaModelo.exportar`;
depois dele os 13 dão de novo as larguras que o Qt quis. As réguas: `test_svg_traco_na_escala_do_desenho[curva,
rota, choke]` e `test_fixar_tracos_conta_exata_e_recusa_giro`. A isca (sem a chamada): 3 failed
(`arquivos/vigia/isca_traco/log.txt`), desfeita por cópia (`gui/desenhos/vista_modelo.py` 090e7d9c…8cc8).

## Os manuais (D-2026-12-20-2)

- As figuras e as capturas refeitas por `scripts/manual_figuras.py` (com o conserto do SVG): o choke depois do
  Calcular (`botao_calcular.click()` em toda janela, recusa sem resultado), a rota em 1100 × 880 px e os recortes
  `janela_rota_nos.png` e `janela_rota_resultados.png` (`DETALHES_JANELA`, `_tabela_inteira`), o riser em
  1100 × 1300 px; os dois diagramas do técnico como mapas mentais do Mermaid (`scripts/manual_word.py`, o tema
  base).
- O manual técnico e o do usuário reescritos na organização ISO (edição 2): o técnico com 22 seções, o Anexo A (a
  matriz de rastreio, as Tabelas A.1 a A.3) e a Bibliografia; 4 figuras, 4 tabelas no corpo e 74 fórmulas em bloco
  numeradas pela seção. O usuário com 17 seções e o Anexo A (os avisos e os erros, a Tabela A.1, gerada); 25
  figuras e 3 tabelas no corpo. A Tabela 3 do usuário saiu de dentro de um item de lista: lá o Word punha a legenda
  no estilo do item, não no de legenda (medido no .docx).
- `scripts/manual_word.py`: o cabeçalho de página (o `header1.xml` da referência do Word; o `fancyhdr` no PDF), a
  edição tirada da 2.ª linha do Markdown, a legenda de cada tabela no lugar de legenda (recusa tabela sem legenda),
  o número de cada fórmula dentro da equação do Word (o pandoc 3.1.3 perde o `\tag` no OMML; medido).
- As provas de que nenhuma equação mudou: a ida e volta do Word, `IDA E VOLTA: 450 de 450 iguais após a
  normalização` (`arquivos/261220_ida_volta_omml.txt`); as fórmulas contra a edição 1 (`git show 84ee49d:…` em
  `arquivos/261220_tecnico_edicao1.md`), `display old/new: 74 74`, nenhuma diferença fora do `\tag` e do rótulo, as
  da linha iguais (`arquivos/261220_compara_formulas.txt`).
- A régua (`tests/unit/test_manuais.py`): `test_estrutura_iso`, `test_figuras_tabelas_e_formulas_numeradas_e_citadas`
  e `test_word_com_cabecalho_legendas_e_numero_de_cada_formula`, nos dois manuais; a matriz lida do Anexo A. A
  primeira corrida achou o `` `$$…$$` `` do texto (código, não fórmula) contado como fórmula: o código na linha sai
  antes da busca. A isca (a fórmula 12.22 com o número 12.21), UMA vez, desfeita por cópia: 1 failed
  (`arquivos/vigia/isca_iso/log.txt`), `docs/manual/pt/MANUAL_TECNICO.md` 0a1e9b4f…6d70.
- O PDF conferido página a página (técnico 32 páginas, usuário 37): o cabeçalho, as legendas, os números das
  fórmulas à direita, a Figura 9 com a célula azul, as Figuras 14 a 16, a Figura 21 (o perfil do riser) e a Figura 4
  do técnico com as linhas.

## Os números

```
$ python scripts/roda_suite.py completo --saida arquivos/vigia/manuais_iso
SUITE: PASS passed=569 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0 tempo=19.1s
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/manuais_iso_coleta
COLETA: 569 nós
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 70 vigiados · 0 mudados · 0 novos · 0 retirados
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=283 achados=0
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/censo_debitos.py
abertos = 14 (A:0 B:0 C:2 D:2 E:3 F:7) | fechados = 13 | sem data de medição = 0
```

O commit da tela sozinho, numa worktree limpa: `SUITE: PASS passed=563`, a catraca OK. No Windows esperam-se 567
passed + 2 skipped.

## O que fechou e o que mudou

- Fechou `MANUAIS-ORGANIZACAO` (os dois em português); `MANUAIS-EN` leva a organização ao inglês.
- A W5: as 2 leituras da D-2026-12-20-1 (a 1 na forma da leitura 4 da -2) e as 6 da D-2026-12-20-2, no roteiro
  `docs/sessions/ROTEIRO_VALIDACAO_UI_2026-12-20_manuais_iso.md`, Parte F.

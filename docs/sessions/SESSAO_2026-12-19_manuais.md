# Sessão — 2026-12-19 · os manuais do usuário e técnico em português (etapa 1)

`[MODELO] Claude Opus 5.5` — um modelo só na sessão inteira.

## O pedido (a palavra do dono)

A ordem de 18:44 UTC: depois das camadas, o manual do usuário e o manual técnico «com todas as equações e métodos
matemáticos que usamos», e depois a fase CFD. «aceita as recomendações» (18:56 UTC, D1 a D10 do plano), «Só citar a
tabela e o código» (19:06 UTC, D10c), «SIM» (20:15 UTC, começar), «todas as equações devem ser editávies assim como os
desenhos» (20:15 UTC) e «apenas em portugues e ingles os manuais» (20:23 UTC). A decisão e as leituras W5 estão na
D-2026-12-19-10. Esta é a etapa 1 (português e a régua); a etapa 2 (inglês e o menu Help) é o débito `MANUAIS-EN`.

## Os números

R4: a árvore no início, `c32c637ad76b23bf7d87c667e059f3ab43dcd578` (`cf19df7`, as leituras do choke confirmadas, por
cima do `2a2ab46` publicado).

```
--- os manuais (tests/unit/test_manuais.py) ---
$ python scripts/roda_suite.py nos --saida arquivos/vigia/manuais -- tests/unit/test_manuais.py
15 passed
$ (isca dos manuais: a linha da Eq. 4.43 tirada da matriz, um ρ_t da Tabela 3-2 escrito, um texto do apêndice
   mudado, um link de figura para um arquivo que não existe)     → 5 failed   (desfeita por cópia; sha256 conferido)
$ python scripts/roda_suite.py completo --saida arquivos/vigia/manuais_completo
1 failed, 552 passed     (test_portoes.py::test_repositorio_sem_defeito_de_texto: comentários HTML nos marcadores e
                          nos SVG do matplotlib; os marcadores viraram títulos 19.1 a 19.3 e uma linha visível)
$ (isca dos manuais 2: a linha da Eq. 4.43 tirada outra vez)   → 2 failed   MANUAL_TECNICO.md fe790ec2…1bc6 de volta
--- o desenho exportado (BUGS.md §25) ---
$ python scripts/roda_suite.py nos --saida arquivos/vigia/exportar  -- tests/unit/test_exportar_desenho.py
4 passed                 (então só as 4 réguas do SVG e do PDF, com o conserto do SVG e do PDF)
$ (isca 1: o SVG na escala 1.0 e o PDF sem setResolution)      → 3 failed   vista_modelo.py 40fdabc1…0eaa de volta
$ python scripts/roda_suite.py nos --saida arquivos/vigia/exportar2 -- tests/unit/test_exportar_desenho.py
2 failed, 8 passed       (test_texto_inteiro_dentro_da_folha[choke-.svg] e [choke-.png]: o rótulo cortado na
                          borda; o conserto é a área exportada, VistaModelo.area_exportada)
$ python scripts/roda_suite.py nos --saida arquivos/vigia/exportar3 -- tests/unit/test_exportar_desenho.py
10 passed
$ (isca 2: a área sem a volta dos textos)                      → 2 failed   vista_modelo.py d65c0da9…802f de volta
--- o fechamento ---
$ python scripts/roda_suite.py completo --saida arquivos/vigia/manuais_completo4   (com os docs da sessão)
SUITE: PASS passed=553 failed=0 errors=0 skipped=0 xfailed=0 quedas=0 limites=0 orfaos_encontrados=0 orfaos_depois=0
$ python scripts/catraca.py verificar
CATRACA: OK — versão código 2 · registrada 2 · 70 vigiados · 0 mudados · 0 novos · 0 retirados · sistema linux
$ python scripts/varredura.py --repositorio
VARREDURA: LIMPA arquivos=277 achados=0 nomes_proibidos=0 (lista ausente) controle_positivo=OK
$ python scripts/check_fixture_archive.py
ACERVO: 1 de 1 íntegros · 1 no disco · OK
$ python scripts/roda_suite.py coleta --saida arquivos/vigia/manuais_coleta
COLETA: 553 nós
$ python scripts/censo_debitos.py
abertos = 13 (A:0 B:0 C:2 D:1 E:3 F:7) | fechados = 12 | sem data de medição = 0     (12 + MANUAIS-EN)
$ (o commit 8cfe5ec sozinho, numa worktree limpa) completo     → SUITE: PASS passed=538; catraca OK
$ (o commit 3c34c8e, numa worktree limpa) completo             → SUITE: PASS passed=553; varredura LIMPA
```

Nenhum número de erosão mudou: a catraca OK (nenhum arquivo vigiado mudou). No Windows: 551 passam + 2 pulados.

## O que se fez

- Os manuais (`3c34c8e`): `docs/manual/pt/MANUAL_USUARIO.md` (14 capítulos e o apêndice das mensagens; o antigo
  `docs/manual/MANUAL.md` movido para cá e reescrito), `docs/manual/pt/MANUAL_TECNICO.md` (§0 a §21, cada equação
  em LaTeX, dois diagramas Mermaid, as três matrizes de rastreio da §19), o índice `docs/manual/MANUAL.md`, o projeto
  de exemplo `docs/manual/exemplos/projeto_exemplo.json`, 22 SVG em `docs/manual/figuras/pt/` e 10 PNG em
  `docs/manual/capturas/pt/`, todos gerados por `scripts/manual_figuras.py` (`exemplo`, `mensagens --lingua pt`,
  `figuras --lingua pt`), e a régua `tests/unit/test_manuais.py` (15).
- O conserto da tela (`8cfe5ec`, BUGS.md §25): o SVG e o PDF do **Export…** da aba Model com os textos das cotas
  legíveis, e nenhum texto cortado na borda (PNG, SVG e PDF); a régua `tests/unit/test_exportar_desenho.py` (10).
- Os números do exemplo, medidos pelo script salvo `arquivos/261219_numeros_exemplo.py` (a saída em
  `arquivos/261219_numeros_exemplo.txt`): a curva 0.014395967310546785 mm/ton e 0.0014395967310546786 mm/ano; a rota
  com a redução do nó 6 no topo (0.03094309860424217 mm/ano); o flexível 0.004133653121347108 mm/ton; a catenária
  a = 242.51060424915187 m, o comprimento 1725.5526108315146 m, o alcance 645.1524464820479 m; o choke V_c =
  219.08902300206645 m/s e 20 %.
- O exemplo do riser usa o MBR de projeto (o padrão da D-2026-12-19-1): com o raio do perfil marcado, todos os pontos
  passam de 50 D e o exemplo viraria uma página de avisos.

## As capturas

Na nuvem: `MATPLOTLIBRC=<venv>/…/mpl-data/matplotlibrc LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=xcb xvfb-run -a -s
"-screen 0 1920x1080x24" .venv/bin/python scripts/manual_figuras.py figuras --lingua pt` (as variáveis só no
comando). A janela principal real (1920 × 1040, os painéis laterais 380 e 470 px), 3 casas decimais, os gráficos a
8 × 5 polegadas; os SVG do matplotlib sem os comentários. Conferidas uma a uma, renderizadas.

## Parte 2 — os manuais em Word e em PDF (D-2026-12-19-11)

O dono, 22:54 UTC: «me fala como uma pessoa vai ler o manual em .md?»; à proposta do Word com as equações nativas e
do PDF, 22:55 UTC: «sim, word né... era para ter sido assim desde o começo, mas tá bom».

O que se mediu no caminho (as ferramentas da nuvem: pandoc 3.1.3, LibreOffice 24.2, XeLaTeX do TeX Live do Ubuntu
24.04, rsvg-convert, o mermaid 11.17.2 do npm):

- O pandoc 3.1.3 escreve cada equação como OMML: 450 equações no manual técnico (74 em bloco), a mesma conta que o
  Markdown tem fora do código (o contador próprio do script e o da régua).
- O pandoc 3.1.3 grava o SVG como `media/rIdN.svgz` e SEM a imagem de reserva em PNG (`<a:blip>` vazio): o script
  renomeia para `.svg` e acrescenta a reserva (`rsvg-convert`, 2000 px), como o próprio Word grava.
- O PDF pelo LibreOffice a partir do .docx: sem o módulo de fórmulas instalado, nenhuma equação; com ele, «\(Eq.
  4.4\)» no lugar de «(Eq. 4.4)» e a Eq. 3.3 cortada em «F(α) = A ¿», com o OMML do .docx certo (o pandoc o lê de
  volta). Recusado: o PDF sai do XeLaTeX, da mesma árvore do pandoc.
- No XeLaTeX: um «ç» num subscrito matemático (sem glifo na fonte matemática; virou `\text{carcaça}`), seis blocos
  de equações que passavam da margem (de 1.4 a 149 pt; partidos), as tabelas com código que passavam por cima da
  coluna vizinha (larguras das colunas pelo texto e o código que quebra depois de `. _ / : , = ( -`) e as figuras
  que o LaTeX levava para longe do parágrafo (`float` com `H`). O script recusa o PDF com um caractere sem glifo ou
  uma linha mais de 1 pt além da margem.
- No Word (o .docx renderizado pelo LibreOffice, só para a paginação): os desenhos dos componentes numa tabela
  saíam maiores que a célula (o pandoc limita a imagem à página); cada imagem de célula ganha a largura da coluna.

```
$ python scripts/manual_word.py diagramas --lingua pt --mermaid /tmp/mmd/node_modules/mermaid/dist/mermaid.min.js
docs/manual/figuras/pt/tecnico_diagrama_1.png · docs/manual/figuras/pt/tecnico_diagrama_2.png
$ python scripts/manual_word.py word --lingua pt         (duas corridas: os 4 arquivos iguais byte a byte)
$ python arquivos/261219_ida_volta_omml.py               (o OMML do .docx lido de volta contra o LaTeX)
IDA E VOLTA: 450 de 450 iguais após a normalização
$ python scripts/roda_suite.py nos --saida arquivos/vigia/word2 -- tests/unit/test_manuais.py
SUITE: PASS passed=21
$ (isca 1: um texto de um bloco Mermaid mudado sem refazer)    → 2 failed (Word/PDF e diagrama)  MANUAL_TECNICO.md bfdb957a…a310
$ (isca 2: o .docx refeito sem a imagem de reserva dos SVG)     → 2 failed (as figuras dos dois)   scripts/manual_word.py e6e80b39…46f0
$ (isca 3: uma equação na linha a mais sem refazer)             → 2 failed (Word/PDF e equações)   MANUAL_TECNICO.md bfdb957a…a310
$ python scripts/roda_suite.py completo --saida arquivos/vigia/word_completo2
SUITE: PASS passed=559 failed=0 errors=0 skipped=0
```

A conferência «abre editável no Word» é estrutural (OMML, ida e volta) e pela régua: o Word em si roda no PC do
dono (roteiro, Parte D).

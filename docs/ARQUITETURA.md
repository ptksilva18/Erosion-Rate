# A arquitetura — as camadas, onde cada peça entra, e o porquê

## As camadas

| pasta | o que mora ali | a regra |
|---|---|---|
| `core/` | o DOMÍNIO: os modelos, as contas, o arquivo do projeto (`core/projeto.py`), as análises e o registro de tipos (`core/analises.py`), a versão do modelo, o gesto de disco que insiste (`core/disco.py`) | ⛔ nenhum import de interface (a régua `tests/unit/test_camadas.py` varre pela AST); vigiado pela catraca |
| `core/dnv/` | os modelos da DNV-RP-O501, UM assunto por módulo (ver «O domínio da erosão» abaixo) | cada equação com o número dela no docstring; avisos e erros como CHAVES (`core/dnv/avisos.py`), nunca texto |
| `core/cfd/` | o CFD: os pontos quentes, a linha de centro exata, os comprimentos e o corte (ver «A preparação do CFD» abaixo), a malha estruturada deles (ver «A malha do CFD»), o escoamento nela, parado (ver «O escoamento do CFD») ou a mudar no tempo (ver «O escoamento no tempo do CFD»), e a areia nele, com a erosão por impacto (ver «A areia e a erosão do CFD») | ⛔ Qt ou processo externo aqui; a erosão de um choque é a de `core/dnv/` (a Eq. 3.1, a F(α), os materiais), chamada e não reescrita; vigiado pela catraca |
| `execucao/` | o que roda FORA do programa (D-2026-12-22-4): a instalação do solver, os utilitários dele, a simulação do escoamento, também no tempo, a corrida das partículas, o estudo de malha e as pastas dos casos no disco | ⛔ Qt e texto de tela aqui; ⛔ `core/` importar daqui (régua `test_camadas.py`); é o único lugar do código que chama o solver; os erros saem como `ErroExecucao` com chave |
| `core/geometria/` | os DESENHOS do componente como dados: primitivas (linha, arco, círculo, polígono, seta, marca, cota, cota de ângulo), em metros e radianos, uma legenda de chaves e as notas; um módulo por componente em `core/geometria/componentes/`, o despacho em `desenho_componente.py` | ⛔ Qt aqui (a tela só pinta); toda coordenada vem do `Caso` e da mesma geometria da norma, refeita à mão na régua `tests/unit/test_geometria.py`; o que não é cotado é esquemático e a nota diz |
| `idiomas/` | os textos da tela em pt, en e es (`idiomas/pt.py`, `en.py`, `es.py`; os das análises por definição em `pt_analises.py`, `en_analises.py`, `es_analises.py`, os do CFD em `pt_cfd.py`, `en_cfd.py`, `es_cfd.py`, os da malha em `pt_malha.py`, `en_malha.py`, `es_malha.py`, os do escoamento em `pt_escoamento.py`, `en_escoamento.py`, `es_escoamento.py`, os do escoamento no tempo em `pt_tempo.py`, `en_tempo.py`, `es_tempo.py` e os da areia e do relatório em `pt_areia.py`, `en_areia.py`, `es_areia.py`, juntados por `juntar_tabelas`), uma chave por texto; `Tradutor` | ⛔ texto de tela fora daqui; ⛔ import de interface (régua `test_camadas.py`); as três línguas com as mesmas chaves e campos (régua `test_idiomas.py`); uma chave em dois módulos é recusada |
| `gui/` | a interface: `gui/main.py` (a janela principal), `gui/dialogs/` (as janelas), `gui/widgets/` (as peças partilhadas), `gui/desenhos/` (a cena do Qt que pinta um `Desenho` e a vista da aba Model), `gui/vista3d/` (a vista 3D da aba Model, sobre a cena de `core/geometria/cena3d.py`), `gui/graficos/` (a tela do matplotlib, um módulo por gráfico e o painel da aba Charts), `gui/tipos/` (o registro das análises por definição: as linhas do Properties e da Results de cada tipo, a janela e o que a janela principal faz igual para todas) | ⛔ conta de domínio aqui; uma peça partilhada existe UMA vez; os pontos de um gráfico vêm prontos do domínio (`core/dnv/sensibilidade.py`, `core/dnv/vida.py`) |
| `scripts/` | os portões e as ferramentas: o vigia, o push gate, a catraca, o censo, o alcance, o acervo, o pré-portão, a varredura | ⛔ produto aqui |
| `instalador/` | o que monta e prova o instalador do Windows (ver «O pacote do Windows» abaixo) | nada do programa importa daqui; só o começo do executável empacotado |
| `scripts/gates/` | as réguas numéricas de portão (`gate_*.py`, uma linha `nome = valor` por número, repr) | determinísticas |
| `tests/unit/` | as réguas (pytest) — as de tela abrem a janela principal real | ⛔ teste que sai da suíte; ⛔ `skip`/`xfail` sem decisão |
| `tests/baselines/fixture/` | o ACERVO: o(s) arquivo(s) de caso, com o `sha256` em `ACERVO.txt` | muda só por decisão registrada |
| `tests/baselines/gates/` | as bases versionadas dos portões e da catraca | regenera-se só por decisão, nunca para passar |
| `docs/` | a memória: decisões, débitos, sessões, handoffs, prompts, roteiros, manual, SPECs | ver o CLAUDE.md |
| `docs/manual/` | os manuais (D-2026-12-19-10): `MANUAL.md` (o índice), `<língua>/MANUAL_USUARIO.md` e `<língua>/MANUAL_TECNICO.md` (pt e en; o técnico continua em `MANUAL_TECNICO_2.md`, porque o GitHub tem um limite de equações por página), `exemplos/projeto_exemplo.json`, `figuras/<língua>/*.svg` e `capturas/<língua>/*.png` — o exemplo, as figuras, as capturas e o apêndice das mensagens saem de `scripts/manual_figuras.py`; `<língua>/MANUAL_*.docx` e `.pdf` e os diagramas `figuras/<língua>/*_diagrama_<n>.png` saem de `scripts/manual_word.py` (D-2026-12-19-11); a escrita das equações para o GitHub e a volta dela ao pandoc, `scripts/manual_equacoes.py` (D-2026-12-27-4) | ⛔ figura ou equação em imagem feita à mão; ⛔ constante de tabela da norma copiada (régua `test_manuais.py`); ⛔ comentário HTML (a varredura) |
| `arquivos/` | ⛔ fora do git: os oráculos, as fontes (PDFs), os pacotes de referência, as medições `AAMMDD_*.py` e as saídas | inventariar a pasta inteira antes de dizer que um dado não existe |

⛔ `.py` novo na raiz; ⛔ módulo ou função duplicada — antes de criar um arquivo, imprime-se o caminho e a justificativa por esta tabela.

## A janela principal (`gui/main.py`)

```
┌───────────────────────────────────────────────────────────────────────────┐
│ File  Edit  View  Tools  Help                                             │
│ [New][Open][Save]                                    (barra de ferramentas)│
├───────────────┬───────────────────────────────────────┬───────────────────┤
│ Project       │  [ Model | Results | Charts ]         │ Properties        │
│ (o projeto e  │   da análise SELECIONADA:             │ (o resumo da      │
│  as análises, │   o desenho cotado / a variável num   │  análise: tipo,   │
│  nome+estado, │   combobox + a tabela / os gráficos   │  estado, entradas,│
│  em cadeia)   │                                       │  resultados…)     │
├───────────────┴───────────────────────────────────────┴───────────────────┤
│ Messages: hora · gravidade · origem · texto — filtro, copiar, exportar      │
├───────────────────────────────────────────────────────────────────────────┤
│ Ready                                        Project: …   Units: SI       │
└───────────────────────────────────────────────────────────────────────────┘
```

- Os docks movem-se, empilham-se em abas e fecham-se (View reabre); a geometria e o estado gravam-se ao sair e
  voltam ao abrir. Sem nada gravado, a janela nasce em 85 % da área útil, centrada, com os docks laterais em 18 % da
  largura e o de mensagens em 22 % da altura: a área de trabalho é a MAIOR (o invariante (viii), medido nas 4 telas).
- O mínimo (800 × 500) cabe na menor área útil prevista: 1366 × 728 a 125 % = 1093 × 582 px lógicos.
- O arquivo do projeto (`core/projeto.py`): JSON UTF-8 estrito (sem NaN, sem chave repetida), gravado de forma
  ATÔMICA (temporário na mesma pasta + fsync + `os.replace`: a falha no meio deixa o arquivo anterior); os erros
  de leitura saem como `ErroProjeto` com chave traduzível. Na janela, o título mostra «nome[*] — Erosion Rate» e o * marca a alteração não salva, medida comparando o TEXTO que
  seria gravado com o da última gravação; New, Open e fechar perguntam antes de descartar (salvar, descartar,
  cancelar). O Save As usa um QFileDialog com sufixo padrão `.json`; a última pasta usada fica nas configurações;
  um caminho na linha de comando abre direto. O ícone do programa é desenhado em código; no Windows o
  AppUserModelID próprio faz a barra de tarefas mostrar esse ícone, e não o do Python.
- **Os ícones** (`gui/icones/`, D-2026-12-26-2): desenhados em código, um traço só (`traco.py`: a `Pena`, as cores do tema claro e do escuro); `acoes.py`
  tem os das ações e das gravidades, `analises.py` um por tipo do registro (**um tipo novo de análise desenha o dele AQUI**; a régua cobra), e
  `na_janela.py` monta a barra e refaz tudo quando o tema muda. O ícone do programa é `gui/widgets/icones.py`; `scripts/gerar_icone.py` escreve-o em
  `instalador/erosion_rate.ico`. A versão do programa mora só em `gui/versao.py`; o About (`gui/dialogs/sobre.py`) lê `LICENSE` e
  `THIRD_PARTY_NOTICES.txt` da raiz. **File → Open example project** abre `docs/manual/exemplos/projeto_exemplo.json` sem caminho.
- **Os textos dos desenhos** (D-2026-12-26-2): `core/geometria/lado_livre.py` escolhe o lado (`lado_livre`, `encaixe`) e desvia um texto de outro
  (`sem_sobrepor`, a vista 3D); `TextoDoDesenho` (`gui/desenhos/cena.py`) pinta o contorno e afasta-se da marca do seu nó na escala da vista ou da folha.
- **As análises** (D-2026-12-18-5): cada cálculo é um objeto `Analise` (`core/analises.py`: id, tipo, nome,
  entradas, dependências) guardado no projeto (formato 2; o 1 migra ao abrir). O REGISTRO `TIPOS` diz, por tipo,
  como validar as entradas guardadas e como calcular — **um tipo novo de análise entra AQUI** (uma linha do
  registro), mais a definição dele em `gui/tipos/registro.py` (ver «As análises por definição», abaixo; a erosão, a
  rota, o riser e a abertura de choke, mais antigas, têm os ramos próprios em `gui/main.py`). O resultado não vai ao
  arquivo; os cálculos valem na sessão (`MainWindow.calculos`) e o estado de cada análise (não calculada, calculada,
  desatualizada, erro de entrada, erro de cálculo, tipo desconhecido) sai de `analises.estado`.
- **Project**: a raiz é o projeto; uma linha por análise (o nome e o estado), debaixo da 1.ª análise de que depende.
  Edit (e o menu de contexto, e o duplo clique): Edit inputs…, Recalculate (F5; ela e as de baixo), Duplicate,
  Rename… (F2), Delete (Del; recusado se outra depende dela). F2 e Del valem só com o foco na árvore. Tools → New …
  abre a janela de uma análise nova, que entra no projeto no 1.º Calcular ou no OK. As perguntas modais ficam em
  métodos isolados (`_pedir_nome`, `_confirmar_apagar`) para as réguas.
- **Properties** (`gui/widgets/propriedades.py`): o resumo da análise selecionada em molduras — a análise (tipo,
  nome, estado, motivo), as entradas (os rótulos e as unidades da janela dela), os resultados, os avisos do último
  cálculo e a cadeia —, números com as casas da tela (o exato na dica e no Copy, D-2026-12-19-4), com os botões
  Edit inputs… e Recalculate; a raiz mostra o projeto. A
  entrada só se edita na janela da análise (um lugar só).
- **Messages** (`gui/widgets/mensagens.py`): UMA lista com o registro, os avisos e os erros (de entrada, de cálculo,
  de arquivo), cada linha com a hora, a gravidade, a análise de origem e o texto; filtro por gravidade, Copy,
  Export… (UTF-8, tabulação, LF) e Clear; clicar numa linha com origem seleciona a análise. Os avisos de UM
  cálculo saem cada um UMA vez. Os textos de aviso e de erro levam `{x!r}` (sem `:g`; régua `test_idiomas.py`) e o
  tradutor os escreve com as casas da tela; a linha guarda o texto exato (Copy, Export e a dica).
  Cada linha é guardada como chave e campos (`gui/widgets/textos.py`: `Chave`, `Lista`, `NomeAnalise`, o nome da
  hora da mensagem) e se escreve de novo quando a língua muda; só o texto de fora (o erro do sistema operacional)
  fica como veio. As colunas da hora, da gravidade e da origem nascem na largura do texto e se arrastam; o duplo
  clique na divisa volta ao texto.
- **Help** (D-2026-12-20-3): User manual e Technical manual abrem o PDF em `docs/manual/<língua>/` na língua da tela
  (`gui/ajuda.py`: `caminho_manual`; o espanhol abre o inglês) pelo leitor de PDF do sistema
  (`QDesktopServices.openUrl`, guardado em `MainWindow.abrir_url` para as réguas trocarem); sem o arquivo ou sem
  leitor, o erro vai ao Messages; depois, About.
- **As larguras das colunas** (`gui/widgets/colunas.py`, BUGS.md §11): uma coluna de tabela que não pode cortar o
  texto (o Messages, a legenda da Model, a grandeza na Results e na janela de erosão) usa o `DelegadoSemQuebra` e a
  `largura_coluna`, medida pelo programa com o recuo que o estilo usa ao desenhar — nunca só a dica do Qt
  (`ResizeToContents`, `resizeColumnsToContents`), que no Windows do dono ficou abaixo do texto.
- **As casas decimais da tela** (D-2026-12-19-4, BUGS.md §17): View → Decimal places (0 a 10, 3 por padrão, ou «All
  digits»), nas configurações do usuário. `idiomas/numeros.py` (`formatar`, `NumeroTela`) e o `Tradutor(lingua,
  casas)` (`numero`, `exato`): todo float que a tela escreve sai com as casas; abaixo de 10^−N, em notação
  científica. `gui/widgets/celulas.py` é a peça ÚNICA da célula de número: o texto da tela e o exato (`PAPEL_EXATO`,
  a dica, o Copy por Ctrl+C e pelo menu de contexto); `TradutorDuplo` escreve o texto e o exato juntos para a dica
  dos textos de situação. O arquivo e as contas guardam o float inteiro. As casas da tela não valem nas caixas de
  entrada, que têm a regra delas:
- **As caixas numéricas** (D-2026-12-21-1, BUGS.md §29): todo campo numérico é uma `CaixaNumerica`
  (`gui/widgets/caixa_numerica.py`), feita por `campo_numerico`: ela guarda o número digitado inteiro, mostra as casas
  do campo quando elas o dizem e todos os dígitos quando não, e recusa à vista o que não é um número da faixa. Quem lê
  a caixa usa `ler`, que devolve o número ou levanta o `ErroEntrada` com o nome do campo; nunca o valor de antes. A
  roda do mouse só muda a caixa, a lista ou o contador com o foco (`gui/widgets/roda.py`: `RodaSoComFoco`,
  `CaixaInteira`). ⛔ `QDoubleSpinBox` do Qt direto numa janela.
- Os resultados ficam PRONTOS e SELECIONÁVEIS: escolhe-se a variável no combobox; a tabela (e, depois, o gráfico) mostra.
- **Model** (`gui/desenhos/vista_modelo.py`): o desenho da análise de erosão SELECIONADA (não precisa calcular), a legenda
  (grandeza, o valor com as casas da tela e o exato na dica, unidade) e as notas; ajuste, zoom pela roda, arraste,
  exportação PNG/SVG/PDF. A caixa ao lado do título escolhe o desenho da rota (`DESENHOS_ROTA`: o isométrico ou a
  vista 3D) e do riser (`DESENHOS_RISER`: o perfil, a seção ou a vista 3D), lembrada por tipo; o desenho 2D e a vista
  3D dividem o lugar (`PilhaVisivel`: a dica de tamanho é a da página À VISTA — a do `QStackedWidget`, a maior de
  todas, esticava a aba para baixo da área visível; BUGS.md §18 e).
- **A vista 3D** (fase 5, D-2026-12-19-5, BUGS.md §18): o domínio monta a cena sem Qt — `core/geometria/malha3d.py`
  (o tubo varrido em meia-esquadria, o tronco, o disco, a esfera) e `core/geometria/cena3d.py` (`cena_rota` com o D
  e o D2 da base; `cena_riser` com `diametro_riser`; cada peça com o `item` dos desenhos 2D, para a cor). A tela:
  `gui/vista3d/vista3d.py` — `dados` (os arrays do OpenGL, o que a régua confere), o `GLViewWidget` do
  pyqtgraph.opengl (a malha com a lanterna `_sombra`; a linha de centro e as marcas por cima, em pixels; os textos;
  os eixos; a grade do fundo), `ajustar` (a câmera do isométrico, a esfera da cena e dos eixos; refeito a cada
  tamanho novo até o primeiro gesto do usuário, `vigiar`) e o PNG. Sem OpenGL (`gl_disponivel`, a
  plataforma «offscreen» das réguas), o aviso no lugar da imagem. ⛔ coordenada calculada na tela.
  **Charts** (`gui/graficos/painel.py`): sensibilidade, perda acumulada e vida, F(α), e os ensaios de validação
  (`core/dnv/validacao.py`, o único gráfico que não usa o caso do projeto); calcula no **Draw**; o
  matplotlib desenha dentro de `rc_context(ESTILO)` (`gui/graficos/tela.py`), sem mexer no estado global. As duas
  abas ficam dentro de `area_rolavel` (regra H: o mínimo funcional não sobe o mínimo da janela principal).
- O resultado e os gráficos aparecem só quando a análise selecionada está CALCULADA (o cálculo da sessão bate com
  as entradas e com as análises de cima): abrir um projeto ou mudar as entradas limpa os dois e redesenha o
  componente (BUGS.md §6.3, §10). O desenho e o gráfico refazem-se só quando a análise, as entradas ou o cálculo
  mudam.
- **A rota** (fase 3, D-2026-12-18-6, BUGS.md §12): o tipo `rota` do registro, o 1.º tipo com BASE
  (`TipoAnalise.base`: depende de exatamente uma análise de erosão calculada; `analises.caso_da_base`,
  `analises.acima_para_calcular`). O domínio: `core/geometria/rota.py` (os nós, a validação, a deflexão, os
  comprimentos, os itens), `core/dnv/rota.py` (cada item = o `Caso` da base com o componente trocado, pelo mesmo
  executor), `core/geometria/isometrico.py` (a projeção e o `Desenho` com as primitivas `Tubo`, `Junta`, `Rotulo`),
  `core/geometria/rota_csv.py`. A tela: `gui/dialogs/rota.py` e `gui/widgets/tabela_nos.py`; na Model,
  `VistaModelo.mostrar_rota` com as cores de `gui/desenhos/escala.py`; na Charts, `PainelGraficos.definir_rota` e
  `gui/graficos/barras_rota.py`. Um tipo novo com base (o flexível da fase 4) segue o mesmo caminho.
- **O arranjo do desenho** (D-2026-12-18-7, BUGS.md §13): onde o usuário arrastou os textos e as linhas de cota
  mora em `Analise.desenho` (a chave `"desenho"` do arquivo), FORA das entradas: mudar o arranjo não desatualiza o
  cálculo; vazio, a chave não vai ao arquivo; o formato segue 2. O domínio: `core/geometria/arranjo.py`
  (`validar` — a leitura estrita, `ValueError` com o campo; `com_rotulo`, `com_cota` devolvem dicionários novos);
  as peças arrastáveis têm `ident` (`Rotulo.ident`, `Cota.ident` em `primitivas.py`: `no:N`, `cota:A-B`,
  `eixo:x|y|z`, de `isometrico.ident_no`/`ident_cota`). A tela: `gui/desenhos/cena.py` (`TextoMovel`, o texto preso
  à âncora por uma linha tracejada; `CotaMovel`, a linha de cota que só anda na normal do tubo, com as linhas de
  chamada presas às pontas; as duas chamam `ao_mover(tipo, ident, valor)` só ao soltar depois de mover),
  `VistaModelo.mostrar_rota(…, arranjo, ao_mudar_arranjo)` e **Reset layout**, `MainWindow._mudar_arranjo` (o `*`
  no título). `ESPACO_ARRASTE` em `vista_modelo.py` dá à cena folga em volta do desenho para o arraste do fundo
  mover a vista mesmo com o desenho ajustado. O sentido da rota inverte-se na tabela
  (`TabelaNos.inverter`), sem física nova.
- **O riser flexível** (fase 4, D-2026-12-19-1, BUGS.md §14): o tipo `riser` do registro, o 2.º com BASE (uma
  análise de erosão de `flexivel`). O domínio: `core/geometria/curvatura.py` (o raio pelos três pontos, o comprimento
  acumulado compensado), `core/geometria/catenaria.py` (a catenária estática pelo arco desde o TDP),
  `core/geometria/riser.py` (as entradas, a validação, o `Perfil`), `core/geometria/pontos_csv.py`,
  `core/dnv/riser.py` (o padrão = a conta da base; com `r_do_perfil`, cada ponto = `replace(base, mbr=R)` pelo
  mesmo executor; `ResultadoRiser.governante`), `core/geometria/desenho_riser.py` (o perfil desenvolvido e a seção;
  `Rotulo.afastamento` põe o nome da camada fora do círculo, preso à camada). A tela: `gui/dialogs/riser.py`
  (regra C′/C″), `gui/widgets/tabela_pontos.py`; na Model, `VistaModelo.mostrar_riser` com a caixa
  Profile/Cross-section (`DESENHOS_RISER`); na Charts, `PainelGraficos.definir_riser` e `gui/graficos/riser.py`
  (a sensibilidade, a vida e o F(α) com `ResultadoRiser.caso_governante`, D-2026-12-19-2; a caixa Chart lista só
  os gráficos de cada seleção, `POR_SELECAO`, D-2026-12-19-3);
  na Results, `MainWindow._mostrar_resultado_riser`. No arnês com o rótulo «riser».
- **A seção do riser pela especificação do duto flexível** (D-2026-12-19-6, BUGS.md §20): os tipos de camada
  (`riser.CAMADAS`, 11) e a família do produto (`EntradasRiser.familia`: `None`, `"II"` ou `"III"`; opcional no
  arquivo, `riser.OPCIONAIS`) moram em `core/geometria/riser.py`; a pilha típica de cada família e a conferência da
  pilha, em `core/geometria/secao_flexivel.py` (`PILHA_TIPICA`, `conferir` → avisos com chave, as 13 `RegraOrdem`,
  cada uma com a fonte no docstring). `core/dnv/riser.py` junta os avisos da conferência por último; nenhum número
  muda. A tela: a caixa da família e o botão **Fill typical layers** em `gui/dialogs/riser.py` (só com a tabela
  vazia; `TabelaPontos.definir_tipos` deixa as espessuras em branco); a família no Properties e na legenda da seção.
  A especificação licenciada mora em `arquivos/fontes/` (fora do git); a tela não a nomeia.
- **Os parâmetros da aba Charts** (D-2026-12-19-7, BUGS.md §21): `Analise.graficos` (a chave `"graficos"` do
  arquivo, FORA das entradas, como o arranjo; vazio, não vai ao arquivo), lido estrito por
  `core/parametros_graficos.py`. `PainelGraficos.definir_caso`/`definir_riser(…, parametros)` põem os valores
  iniciais e depois os guardados (`_valores_iniciais`, `_aplicar`; o valor que não vale para o caso fica o
  inicial); o gesto do usuário chama `ao_mudar_parametros` (o que o programa põe nos controles não chama: o contador
  `_enchendo`); `MainWindow._mudar_graficos` guarda e põe o `*` no título.
- **O zoom do desenho 2D** (D-2026-12-19-8, BUGS.md §22): `VistaDesenho.ajustada` em `gui/desenhos/vista_modelo.py`
  — o `ajustar` liga, a roda, o arraste do fundo e a tecla que rola desligam (o arraste de um texto ou de uma cota
  não muda a posição e não desliga); `resizeEvent` só refaz o ajuste com ela ligada; senão a âncora do centro
  (`AnchorViewCenter`) guarda o ponto do meio. A mesma regra da vista 3D (`vigiar`).
- **A abertura mínima de choke na Model e na Charts** (D-2026-12-19-9, BUGS.md §24): `MainWindow._mostrar_vistas`
  tem um ramo por tipo (a erosão, a rota, o riser, o choke) e um para o tipo sem desenho nem gráfico
  (`VistaModelo.mostrar_sem_desenho`, `PainelGraficos.definir_sem_grafico`, com o nome do tipo) — um tipo NOVO que
  não ganhar ramo cai nesse, nunca no caso vazio da erosão. O domínio, sem física nova: `core/dnv/choke_graficos.py`
  (os degraus da Figura 4-8 pela própria `choke_abertura.abertura_minima`, a curva V_c × ΔP por
  `choke_abertura.velocidade_por_queda`, a queda em cada fronteira), `core/geometria/choke_corte.py` (o corte
  esquemático, sem cota) e `core/geometria/choke_3d.py` (a cena 3D cortada; `malha3d.setor_anular`, o sólido de
  revolução fechado entre dois ângulos, as faces para fora). A tela: `VistaModelo.mostrar_choke` (a caixa
  Schematic cut/3D view, `DESENHOS_CHOKE`), `PainelGraficos.definir_choke` e `gui/graficos/choke.py` (a legenda
  fora dos eixos, em uma coluna).
- **O desenho exportado** (`VistaModelo.exportar`; BUGS.md §25 e §27): o SVG e o PDF com a área de
  `VistaModelo.area_exportada` (os textos na escala da folha); o SVG do `QSvgGenerator` passa por
  `gui/desenhos/svg_traco.py` (`fixar_tracos`), que escreve em cada linha a espessura na escala do grupo, no lugar do
  `vector-effect="non-scaling-stroke"` que o Word e o rsvg ignoram. Uma matriz de grupo com giro ou escala desigual
  é recusada, não aproximada.
- **As análises por definição** (D-2026-12-21-2 a -4, BUGS.md §33): a vazão de areia pela sonda, a gestão de areia, o
  ensaio de material e o diagnóstico de falha de choke entram na tela por uma `Definicao` em `gui/tipos/registro.py`
  (os textos do menu e da árvore, a janela, as linhas do Properties e da Results, quais bases servem, se há gráfico),
  sem ramo próprio em `gui/main.py`: `gui/tipos/principal.py` (`AnalisesPorDefinicao`, uma base da `MainWindow`) faz por
  todas o menu Tools, a janela com a lista das bases, o Calcular, o OK, o Properties e as três abas. **Um tipo NOVO
  entra assim**: a conta em `core/dnv/`, a linha em `core/analises.py`, `gui/tipos/linhas_<tipo>.py`,
  `gui/dialogs/<tipo>.py` (herda `JanelaAnalise`, de `gui/dialogs/analise.py`), `gui/graficos/<tipo>.py` quando há
  gráfico, os textos nas três línguas, a `Definicao`, o rótulo no arnês das janelas, o projeto de exemplo e os dois
  manuais. A base que deixou de servir continua na lista da janela, e a conta diz o motivo (`bases_do_tipo`).
- **O material do usuário** (D-2026-12-21-7, BUGS.md §36): o material de um caso pede-se SEMPRE a
  `material_alvo.do_caso`, nunca a `materiais.material(caso.material)`, que só conhece a biblioteca. A análise de erosão
  depende de outra num caso só: o K e o n de uma análise de ensaio; o arquivo guarda a ligação, e
  `analises._erosao_com_ensaio` completa o caso no cálculo. Quem usa o caso calculado (as análises de baixo, os gráficos,
  o Properties) lê o `Calculo.objeto`, ou `analises.caso_para_ver` antes da conta, e não as entradas guardadas. O
  Calcular da janela de erosão passa pela janela principal (`_calcular_erosao`), que grava o caso só se a conta sai.
- **A preparação do CFD** (D-2026-12-22-3, BUGS.md §40): uma análise por definição que aceita três tipos de base
  (`TipoAnalise.bases`: rota, riser ou erosão) e recebe da de cima o objeto E o resultado, como foram calculados. A conta é de
  `core/cfd/` (ver «A preparação do CFD», abaixo); a janela, `gui/dialogs/cfd.py`; as linhas, `gui/tipos/linhas_cfd.py`; os
  textos, `idiomas/<língua>_cfd.py`. Na Model, três desenhos (`DESENHOS_CFD`: os pontos quentes, o corte e o 3D); o clique
  num número escolhe o alvo e recalcula. O arquivo guarda a escolha, nunca a lista nem o corte, que saem da base.
- **A malha do CFD** (D-2026-12-22-4, BUGS.md §41): da mesma análise; as entradas dela são a chave «malha» das entradas. As
  páginas Mesh e Generate são `gui/dialogs/cfd_malha.py`; as linhas, `gui/tipos/linhas_malha.py`; na Model, mais três
  desenhos (o corte, a seção e o 3D da parede). A geração é da janela principal, e não do diálogo, que se pode fechar no meio:
  a classe de mistura `MalhaCFD` (`gui/tipos/malha_cfd.py`) guarda a instalação e a pasta base DESTA máquina nas
  configurações, e `gui/servico_cfd.py` roda UM trabalho de cada vez numa linha de execução à parte; o passo vai à barra de
  estado e o fim ao Messages. `Analise.pasta` guarda onde a malha está, FORA das entradas: gerar não desatualiza o cálculo. A
  falha de uma geração é do projeto e da análise dela, e sai ao trocar de projeto. A janela do ambiente é
  `gui/dialogs/ambiente_cfd.py`.
- **O escoamento do CFD** (D-2026-12-23-1, BUGS.md §42): da mesma análise; as entradas dele são a chave «escoamento» das
  entradas. As páginas Flow e Simulate são `gui/dialogs/cfd_escoamento.py`; as linhas, `gui/tipos/linhas_escoamento.py`; na
  Charts, três gráficos (`gui/graficos/escoamento_cfd.py`: os resíduos e os monitores, que andam com a simulação, e a parede ao
  longo do tubo); na Model, mais seis desenhos (a velocidade e a pressão no corte, a velocidade na seção, a tensão, a pressão e o
  y⁺ na parede em 3D), com a barra de cores de `gui/desenhos/cores_campo.py`. A classe de mistura `EscoamentoCFD`
  (`gui/tipos/escoamento_cfd.py`) pede o trabalho ao mesmo `gui/servico_cfd.py` da malha: um de cada vez. O número de processos é
  DESTA máquina: fica nas configurações, fora do projeto, e a janela o mede quando o usuário pede.
- **A areia e a erosão do CFD** (D-2026-12-23-2, BUGS.md §43): da mesma análise; as entradas dela são a chave «areia» das entradas. As
  páginas Sand e Erosion são `gui/dialogs/cfd_areia.py`; as linhas, `gui/tipos/linhas_areia.py`; na Charts, três gráficos
  (`gui/graficos/erosao_cfd.py`: a erosão ao longo do tubo, o pico com o número de partículas e o estudo de malha); na Model, mais dois
  desenhos em 3D (o mapa da erosão com os pontos numerados e as trajetórias). A classe de mistura `ErosaoCFD` (`gui/tipos/erosao_cfd.py`)
  pede os dois trabalhos, a erosão e o estudo, ao `gui/servico_cfd.py`. O mapa e as trajetórias só se leem do disco quando um desenho os
  pede. O relatório (`gui/relatorio_cfd.py`) é uma página HTML com tudo dentro; o PDF sai dela.
- **O escoamento no tempo do CFD** (D-2026-12-24-2, BUGS.md §46): da mesma análise; as entradas dele são a chave «tempo» das entradas. A página
  In time é `gui/dialogs/cfd_tempo.py`; as linhas, `gui/tipos/linhas_tempo.py`; na Charts, um gráfico (`gui/graficos/tempo_cfd.py`: os dois monitores,
  que andam com a simulação, com a média e a janela); na Model, mais três desenhos do corte pelo eixo (`gui/desenhos/vista_instantes.py`: a velocidade em
  cada instante, com a barra de `barra_instantes.py`, a média e a oscilação), lidos do disco em segundo plano (`gui/leitor.py`). A classe de mistura
  `TempoCFD` (`gui/tipos/tempo_cfd.py`) pede o trabalho ao `gui/servico_cfd.py`.
- **A sonda e o choke no CFD** (D-2026-12-24-4, BUGS.md §49): da mesma análise; a haste de uma sonda são três entradas soltas dela, e as medidas de um choke a chave «choke».
  A página Choke é `gui/dialogs/cfd_choke.py`, e os campos da haste, `gui/dialogs/cfd_sonda.py`, no grupo do ponto quente: só aparecem com uma base que tem um deles (`gui/tipos/linhas_base.py`). As linhas, `gui/tipos/linhas_haste.py` e `linhas_choke.py`; na Charts, um gráfico
  (`gui/graficos/partes_cfd.py`: a erosão de cada parte de um choke); na Model, os desenhos do corte trazem a haste e a guarnição.
- **A vista 3D de um componente** (D-2026-12-24-4): a segunda escolha da caixa ao lado do título, com uma análise de erosão (`DESENHOS_COMPONENTE` em `gui/desenhos/vista_modelo.py`; a cena, `core/geometria/componente_3d.py`).
- **As cores dos campos do CFD** (D-2026-12-25-2, BUGS.md §50): o botão **Colours** em cima do desenho e o menu têm as mesmas ações (`gui/desenhos/comandos_cores.py`). A paleta, os valores suaves, o número de cores e as linhas da malha são do programa (nas configurações desta máquina); a faixa de cada
  desenho é da análise (`Analise.campos`, `core/parametros_campos.py`), FORA das entradas, como o arranjo e os parâmetros dos gráficos.
- **As equações do usuário** (D-2026-12-25-3, BUGS.md §50): da mesma análise, também em `Analise.campos`. A janela é `gui/dialogs/equacoes.py`; as linhas, `gui/tipos/linhas_equacoes.py`; os gráficos, `gui/graficos/equacao_cfd.py`. A classe de mistura `EquacoesCFD` (`gui/tipos/equacoes_cfd.py`)
  põe cada uma nas abas que a mostram, e lê os arquivos em segundo plano (`gui/leitor.py`): uma leitura de cada vez, e a última que se pede é a que vale.
- **A parede que recua do CFD** (D-2026-12-25-4, BUGS.md §50): da mesma análise; as entradas dela são a chave «recuo» das entradas. A página Receding wall é `gui/dialogs/cfd_recuo.py`; as linhas, `gui/tipos/linhas_recuo.py`; na Charts, dois gráficos (`gui/graficos/recuo_cfd.py`); na Model, três
  desenhos (a parede gasta em 3D e a cova em dois cortes), com a barra das etapas. A classe de mistura `RecuoCFD` (`gui/tipos/recuo_cfd.py`) pede o trabalho ao `gui/servico_cfd.py`, e pergunta antes de uma ação que tira o valor da conta. No relatório, `gui/relatorio_recuo.py`.
- **As camadas do duto flexível** (D-2026-12-25-5, BUGS.md §51): da análise de riser. O botão **Layer data…** da tabela das camadas abre `gui/dialogs/camada.py`, com os campos da forma dela e as contas refeitas a cada tecla; o texto de uma camada na tabela é de `gui/widgets/texto_camadas.py`. Na Model, a
  seção mostra os fios, os perfis e a tira, e há a vista 3D das camadas descascadas.
- **A carcaça exata no CFD** (D-2026-12-25-6, BUGS.md §51): da mesma análise de CFD; as entradas dela são a chave «carcaca» das entradas. A página Carcass é `gui/dialogs/cfd_carcaca.py`, que só aparece com uma base que é um duto flexível, com a tabela do passo em `gui/widgets/tabela_passos.py`; as linhas,
  `gui/tipos/linhas_carcaca.py`; o nome de cada parte da parede-alvo, de um choke ou de uma tira, `gui/widgets/partes.py`.
- **A câmera e o mouse da vista 3D** (D-2026-12-25-1, BUGS.md §50): a câmera é do domínio (`core/geometria/camera3d.py`: um centro, uma distância e um quaternio, sem Qt e sem polo), e a tela só a mostra. `gui/vista3d/navegador.py` traduz os gestos e as teclas; `comandos.py` tem as vistas e as preferências, as
  mesmas na barra e no menu; `tela_gl.py` é a janela do OpenGL, com as duas projeções; `triade.py`, os eixos do canto.
- **Quem desenha a vista 3D** (D-2026-12-27-5, BUGS.md §57): criar a `QApplication` já carrega o driver da placa de vídeo dentro do programa, e um driver com defeito fecha-o sem mensagem. No Windows, `gui/vista3d/escolha_gl.py` pergunta antes: a placa, o
  processador (o `opengl32sw.dll` do Qt) ou ninguém, pela prova `prova_gl.py` num processo à parte, e guarda a resposta nas configurações (o grupo `video`) até a placa, o driver ou a versão do programa mudarem, ou até uma vez em que a janela não chegou a abrir. ⛔ OpenGL antes de
  `escolha_gl.aplicar`; ⛔ outro processo do programa que não passe pelo `entrada.py` quando empacotado.
- **A erosão que o programa não lê** (BUGS.md §30): `MainWindow._mostrar_vistas` leva o erro das entradas
  (`analises.erro_das_entradas`) às abas Model e Charts, que o dizem; «nenhuma análise de erosão selecionada» é só
  para quando não há seleção.

## As janelas (`gui/widgets/accessible_window.py` — a peça ÚNICA)

Toda janela de diálogo herda `JanelaAcessivel`. As regras e o porquê:

| # | a regra | o porquê |
|---|---|---|
| A | o conteúdo rola; os botões de diálogo (OK, Cancel, Close…) numa barra FIXA fora da rolagem | numa tela pequena o usuário sempre alcança confirmar e cancelar |
| B | com abas, CADA página na sua própria rolagem | o Qt dá ao conjunto de abas o tamanho da aba mais alta: com uma rolagem só, a aba alta infla a janela e deixa sobra nas outras |
| C | nasce no tamanho NATURAL da página que abre, com a largura da barra vertical e a dos títulos de todas as abas já contadas, preso na área útil | numa tela grande nasce inteira; numa pequena, rola. Sem o lugar da barra vertical, a página que cresce depois (um motivo de recusa, um campo que se mostra) trazia também a horizontal (BUGS.md §29) |
| C′ | uma janela pode declarar `fracao_inicial` (largura, altura) da área útil: nasce no MAIOR entre o natural e essa fração, medida por fora, presa na área útil (a de erosão: 0,57 × 0,784 — D-2026-12-18-1) | uma janela de trabalho com abas largas nasce no tamanho em que o usuário trabalha, em qualquer monitor |
| C″ | junto da fração, `proporcao_maxima` (largura, altura) em inteiros: a largura da fração não passa de altura × largura // altura, nunca abaixo do natural (a de erosão: 1459 : 1091 — D-2026-12-18-4) | dois monitores entregues pelo sistema como uma tela só davam uma área útil de ~5120 px e uma janela esticada de ~2918 px |
| D | depois de nascer, só o usuário muda o tamanho | o «dimensionamento automático» (um cálculo, uma aba, um aviso mexendo na janela) desorienta o usuário |
| E | nada de tamanho fixo na janela | o usuário aumenta, diminui e maximiza |
| F | formulários com `formulario()`, `campo_numerico()` e `campo_escolha()` dentro de molduras (`QGroupBox`); várias molduras na mesma página alinham-se com `alinhar_formularios()`: rótulos numa coluna, campos noutra — a MESMA coluna em todas as molduras —, os numéricos na mesma largura, as escolhas (combobox) com pelo menos essa largura e NUNCA mais estreitas que o item mais longo (`CaixaEscolha`: o mínimo é a própria dica, que acompanha a lista traduzida ou trocada), a unidade à direita; uma coluna de controles que rola só na vertical usa `RolagemVertical` (o mínimo dela é a largura que o conteúdo pede) | sem o alinhamento entre molduras, cada uma acha a sua coluna e os campos ficam em escada; nenhum parâmetro solto fora de moldura; uma caixa espremida corta o texto (GRAF-ESCOLHA-CORTADA, BUGS.md §8) |
| G | textos longos com `rotulo_longo()` (quebram a linha) | um aviso comprido não pode alargar a janela |
| H | gráficos e tabelas com um MÍNIMO FUNCIONAL (a menor altura em que desenham), dentro da rolagem da página | um gráfico com 0 px de altura quebra o desenho (matriz singular) e some da vista |
| I | o OK não fecha a janela com uma entrada recusada: num número recusado de uma caixa em uso, vai à aba e à caixa, com o motivo na dica ao lado dela; em outra entrada que a análise não lê (uma célula de tabela), marca a célula e escreve o motivo acima dos botões; o Cancel fecha sempre (D-2026-12-21-1) | o OK da rota e do riser fechava a janela e jogava fora a tabela digitada por causa de uma célula (BUGS.md §29) |

**Os invariantes** que a régua `tests/unit/test_janelas_acessiveis.py` mede (pela janela principal, em processo filho,
em 1366 × 728 e 1920 × 1040, a 100 % e a 125 %): (i) nasce inteira na área útil · (ii) os botões de diálogo visíveis,
dentro da janela e da área útil, em todo gesto · (iii) trocar de aba e calcular não mudam o tamanho · (iv) diminuída
ao mínimo, a janela DIMINUI de fato e a página rola · (v) maximizar faz crescer e restaurar volta ao tamanho de antes ·
(vi) o mínimo cabe na área útil · (vii) numa tela em que caiba, a página que abre aparece inteira · (viii) na
janela principal, a área de trabalho (as abas do centro) tem pelo menos metade da altura e da largura. A página «General»
da janela-modelo é mais alta que 582 px de propósito: em 1366 × 728 a 125 % a régua prova o caminho «presa à área útil
e rolando»; nas outras telas, o caminho «nasce inteira». O arnês confere, antes de medir, que o Qt aplicou MESMO a
tela declarada (`conferir_tela`): o caminho do arquivo da tela vai relativo, porque o Qt separa os argumentos da
plataforma por «:» e o «C:» do Windows os partiria. A régua `tests/unit/test_formularios.py` prova o alinhamento:
todo campo numérico na mesma coordenada x e na mesma largura, entre as molduras. Toda janela nova entra no arnês
(`tests/harness_janelas.py`) e na régua dos formulários.

**A fonte e a imagem nas réguas** (D-2026-12-21-5, BUGS.md §31 e §32): `tests/harness_janelas.py` aponta o Qt para as
fontes do sistema antes de a aplicação nascer e, no Windows, usa a Segoe UI 9 das janelas (`configurar_fontes`,
`aplicar_fonte`); `problema_da_fonte` recusa a medida sem fonte. A plataforma «offscreen» das réguas não cria contexto
OpenGL: a imagem da vista 3D confere-se à parte, na plataforma nativa (`tests/imagem_3d.py`,
`tests/unit/test_imagem_3d.py`); no Linux ela precisa de `xvfb` e `libgl1-mesa-dri` e, sem eles, CAI e diz o que
instalar; no Windows uma janela aparece por um instante.

## O domínio da erosão (`core/dnv/`) — DNV-RP-O501, edição 2015 emendada 2021

```
Caso (caso.py: todas as entradas, unidades do usuário)
  └─ executor.py ── escoamento/ ── superficial.py (4.6–4.8) · mistura.py (4.9–4.11) · black_oil.py (4.12–4.18)
       │                          └ estado.py (U_p = V_m, Q_m; Tabela 4-1 do fluido como avisos)
       ├─ areia.py (4.19, 4.20, g/s, ton/ano, kg/s) · agentes.py (Tabelas 5-1, 5-2) · materiais.py (Tabela 3-2)
       ├─ material_alvo.py (o material do caso: o da biblioteca ou o do usuário, com os avisos dele)
       ├─ base_empirica.py (os modelos sem K, de tubo de aço e quartzo: os avisos fora dessa base e o lado do erro,
       │                    D-2026-12-22-1 e -2)
       ├─ fator_geometria.py (Tabela 4-2) · limites.py (Tabela 4-1; fora_de_faixa, que os gráficos contam)
       └─ componentes/ ── tubo_reto (4.5) · solda (4.6) · curva (4.7) · te_cego (4.8) · reducao (4.9)
                          sonda (4.10) · flexivel (4.11) · choke_galeria (Tabela 4-5) · saidas (mm/ton, mm/ano, mm)
             usam: angulo.py (3.3, 3.4) · correcao_c2.py (4.25/4.53/4.59) · resposta.py (3.1, 3.2, 4.1–4.5)
                   parada_grao.py (quanto um grão anda até parar: o aviso da curva com gás leve, D-2026-12-23-3)
                   constantes.py (cada constante com a origem) · resultado.py (Resultado, intermediários)
ferramenta com janela própria: choke_abertura.py (Figura 4-8; gui/dialogs/choke.py)
                               choke_graficos.py (os degraus e a curva V_c × ΔP para a aba Charts, D-2026-12-19-9)
análises por definição (gui/tipos/): sonda_inversa.py (4.10, Eq. 4.63; base = a erosão da sonda)
                               ensaio_ajuste.py sobre ensaio_material.py (Apêndice B.10)
                               gestao_areia.py (2.4, 2.6, 2.7.1, Tabela 2-1) · salvaguardas.py (2.7.2, 2.8)
                               choke_diagnostico.py (4.12.4, Tabela 4-4)
                               escala_escoamento.py (todas as vazões × um fator, para os gráficos contra a velocidade)
                               entradas.py (a leitura estrita das entradas guardadas)
sobre o executor (sem física nova): sensibilidade.py (o executor com UM campo trocado; F(α) de 0° a 90°)
                                    vida.py (E(t) = E_L,y·t; t_vida = e_adm/E_L,y)
                                    validacao.py (o executor nos ensaios do acervo contra o medido, D-2026-12-18-3;
                                    lê tests/baselines/fixture/casos_dnv.json, a fonte única dos números)
core/geometria/ ── primitivas.py · trechos.py · desenho_componente.py (o despacho, as validações)
                   rota.py · isometrico.py · rota_csv.py · arranjo.py (o arranjo dos textos e das cotas, D-2026-12-18-7)
                   curvatura.py · catenaria.py · riser.py · pontos_csv.py · desenho_riser.py (o riser, D-2026-12-19-1)
                   secao_flexivel.py (a pilha típica e a conferência da seção, D-2026-12-19-6)
                   choke_corte.py · choke_3d.py (o esquema do choke de gaiola em 2D e em 3D, D-2026-12-19-9)
core/parametros_graficos.py (a leitura estrita dos parâmetros da aba Charts de cada análise, D-2026-12-19-7)
                   componentes/ ── um desenho por componente (curva, flexível, tê, redução, tubo reto, solda, sonda, choke)
```

- Uma conta devolve um `Resultado`: E_L,m [mm/ton] sempre; E_L,y [mm/ano] com a carga de areia; E [mm] com a
  carga total; os intermediários (valor, unidade, equação) e os avisos (chaves). A tela mostra tudo com as casas
  escolhidas e o `repr` na dica e no Copy (D-2026-12-19-4).
- Os avisos nunca param a conta (fora da Tabela 4-1, ângulo fora da faixa de validade); `ErroEntrada` para.
- As leituras da norma onde ela é ambígua: D-2026-12-17-2. O oráculo e o acervo: D-2026-12-17-3.
- A janela `gui/dialogs/erosao.py` (Tools → New erosion analysis…, ou Edit inputs… numa análise de erosão; edita
  UMA análise, `id_analise`): as abas Componente, Fluido, Areia e Resultados;
  os campos de cada componente vêm de `gui/widgets/campos_erosao.py`; o texto do resultado, de
  `gui/widgets/formatacao.py`. Os avisos do cálculo vão ao dock Messages (um lugar só). Ela entra no arnês
  (`tests/harness_janelas.py`, rótulo «erosao») ao lado da janela-modelo, e na régua `tests/unit/test_janela_erosao.py`.
- A janela `gui/dialogs/choke.py` (Tools → New minimum choke opening analysis…, ou Edit inputs…): uma página,
  OK/Cancel (o OK guarda as entradas na análise); chama
  `choke_abertura.calcular` e mostra o `repr`; os avisos vão ao dock Messages. No arnês com o rótulo «choke» e na
  régua `tests/unit/test_janela_choke.py`.
- A licença da norma: a cópia em PDF é de uso pessoal do dono e mora em `arquivos/fontes/` (fora do git). ⛔ PDF,
  figura ou texto copiado da norma no repositório; citam-se a secção e o número da equação.

## A preparação do CFD (`core/cfd/`) — a etapa F1 do plano (D-2026-12-22-3)

```
a análise base calculada (rota, riser ou componente) + CasoCFD (caso_cfd.py: a escolha do usuário, a leitura estrita)
  └─ dominio.py ── tracado.py ── linha_centro.py (a reta, o arco e a catenária pelo comprimento de arco)
       │                       └ biarcos.py (a linha pelos pontos do riser: os círculos pelos três pontos, unidos na tangente)
       ├─ alvo.py (o registro dos pontos quentes em ordem, o lugar do impacto e a região do alvo)
       ├─ comprimentos.py (a montante: a reciclagem com a folga e a relaxação da areia; a jusante: o piso; cada termo com a origem)
       └─ recorte.py (o corte que não parte componente, as extensões e o que ficou de fora)
  desenho.py (os pontos quentes sobre a base e o corte em escala) · cena.py (o 3D, com as peças de core/geometria/cena3d.py)
```

- Nenhuma física nova da erosão: os números são os da base. Nenhum programa externo e nenhum Qt.
- A geometria é EXATA e recusa o que não se constrói (`erro.cfd.nao_cabe`); o desenho 3D da rota, que mostra um canto no
  lugar de uma curva que não cabe, é outro (`core/geometria/cena3d.py`).
- Tudo se mede pelo comprimento de arco s da linha de centro: o alvo, os componentes, o corte e as cotas.

## A malha do CFD (`core/cfd/`, `execucao/`) — a etapa F2 do plano (D-2026-12-22-4)

```
Dominio (o corte da F1) + CasoMalha (caso_malha.py: as entradas da malha, a leitura estrita)
  └─ projeto_malha.py ── camada_limite.py (a altura da 1.ª célula pelo y⁺; o grão)
       │              ├─ secao_malha.py (a seção em «O»: as camadas, a transição e o núcleo)
       │              ├─ pernas.py (a linha cortada nos tês) · esquadria.py (a meia-esquadria do tê)
       │              ├─ parede.py (os cantos e as camadas paralelas à parede) · cordao.py (a solda)
       │              ├─ varredura.py (o triedro que não torce) · estacoes.py (os s em que há seção)
       │              └─ malha_tubo.py → malha_bloco.py (os tubos juntos: pontos, volume, impressão digital) · topologia.py
  janela_malha.py · desenho_malha.py · desenho_malha_corte.py · cena_malha.py (os desenhos, dos mesmos pontos)
  referencia.py (o desenho que o gerador do solver monta) · dicionario.py (o formato de arquivo) · caso_disco.py (a pasta)
  qualidade.py (o relatório do verificador e os limites)

execucao/gerar_malha.py: escrever → gerar os blocos → pôr os pontos no lugar → verificar → trocar pela anterior
  ├─ ambiente.py (achar e ler a instalação, montar o ambiente por sistema) · processo.py (rodar, parar, o log)
  └─ pastas.py (onde ficam, de quem são, a troca; pelo core/disco.py, que insiste com o arquivo que o Windows diz em uso) ·
     estado.py (em que pé está no disco) · prova.py (o teste da instalação)
```

- O programa calcula TODO ponto; o gerador do solver só monta as células de um desenho de referência com as mesmas ligações, e
  `referencia.ordem_dos_pontos` reconhece cada ponto dele. A malha que vai aos desenhos é a que vai ao disco.
- A malha só é aceita com o verificador do solver aprovando E as contagens e o volume iguais aos previstos.
- A impressão digital (`Malha.impressao`) cobre tudo o que decide o lugar dos pontos; `VERSAO` em `malha_bloco.py` sobe quando a
  mesma entrada passa a dar outros pontos. O registro da pasta (`caso.json`) a guarda, e o projeto só guarda o caminho.
- ⛔ Comparar duas impressões digitais com `==`: vêm às vezes de computadores diferentes, com outro último bit. `digital.mesma` (`core/cfd/digital.py`)
  compara a parte exata e, senão, a assinatura com tolerância; uma impressão nova compõe-se com `digital.exata` e `digital.selar`.
- ⛔ Nada de um computador no código: a instalação se procura ou se aponta, a pasta se escolhe, e o tamanho da malha não tem
  limite pela memória. As réguas que usam o solver de verdade se pulam sozinhas onde ele não está; as outras usam um solver
  imitado (`tests/solver_imitado.py`).

## O escoamento do CFD (`core/cfd/`, `execucao/`) — a etapa F3 do plano (D-2026-12-23-1)

```
Malha (a da F2) + CasoEscoamento (caso_escoamento.py: as entradas do escoamento, a leitura estrita)
  └─ escrita_escoamento.py ── fluido.py (a mistura da base, o Reynolds, o Mach, o modelo de turbulência)
       │                    ├─ contorno.py (a entrada reciclada, a parede, a saída)
       │                    ├─ numerica.py (os esquemas, os solvers lineares, a relaxação, o controle) · monitores.py (o que se mede)
       │                    ├─ decomposicao.py (as fatias ao longo do tubo, uma por processo)
       │                    └─ partida.py (levar o escoamento de uma malha à de saída alongada)
       └─ campos.py · dicionario.py (o formato de arquivo) · caso_disco.py (o registro da pasta, também pelo core/disco.py)
  monitores.py (a leitura, enquanto o solver roda) → convergencia.py (os resíduos E os monitores)
  ordem_celulas.py · faces_parede.py (de que tubo, estação e lugar é cada valor do disco)
       → resultado_escoamento.py (os campos, os números, as conferências e os avisos) ── energia.py (a do fluido em cada célula contra a da entrada; também em cada instante gravado)
            → plano_corte.py · desenho_campos.py · cena_campos.py (os desenhos)

execucao/simular.py: a malha de agora → preparar → dividir → partir → resolver (olhando os monitores) → juntar → medir
  ├─ medir_processos.py · processadores.py (com quantos processos, medido nesta máquina) · relogio.py (o tempo por iteração)
  └─ processo.py · arvore.py (o solver com os filhos dele: parar, ou o programa cair, acaba com todos)
       └─ grupo_windows.py (no Windows: o processo só anda depois de estar no grupo, e parar espera cada um acabar)
```

- O solver roda sem parada própria: quem diz que convergiu é o programa, pelos arquivos dos monitores, de PASSO em PASSO iterações
  contadas de onde a corrida parte (`convergencia.quando`). O resultado é o da PRIMEIRA em que os critérios valeram, por mais que o
  solver tenha andado enquanto isso.
- Uma corrida parada, que esgotou as iterações ou que o computador interrompeu continua da última gravação que se aproveita
  (`estado.py`); outra entrada qualquer do escoamento ou da malha muda a impressão digital, e a corrida recomeça.
- Uma conta que diverge para na hora, com a iteração e o log (`simular._divergiu`); com o fluido voltando pela saída, a saída se
  alonga e a conta parte do que já havia.
- Os campos do disco voltam ao tubo, à estação e ao lugar na seção pela ordem em que o gerador numera as células, conferida contra
  o solver de verdade (`tests/unit/test_escoamento_de_verdade.py`).

## O escoamento no tempo do CFD (`core/cfd/`, `execucao/`) — a etapa F5 do plano, primeira parte (D-2026-12-24-2)

```
Escoamento gravado (o da F3, convergido ou não) + CasoTempo (caso_tempo.py: as entradas, a leitura estrita)
  └─ escrita_tempo.py ── numerica_no_tempo.py (os esquemas do permanente com a derivada no tempo, o passo pelo Courant, os quadros)
       (a pasta no_tempo/ do caso: a malha por ligações, a última iteração do permanente como partida, o espaço que vai ocupar)
  monitores.py (os mesmos do permanente, com o instante no lugar da iteração)
  passagem.py (quanto o fluido leva para atravessar a geometria: o aviso do começo curto)
       → media_no_tempo.py (o começo que sai, a média do resto e o erro dela)
            → assentou_no_tempo.py (o primeiro quadro em que tudo se cumpre: o começo passou, os erros, a janela inteira)
                 → tempo_disco.py (o registro da pasta, a impressão digital, os avisos)
  instantes_corte.py (a velocidade no corte pelo eixo em cada quadro, a média e a oscilação)

execucao/simular_tempo.py: preparar → dividir → resolver (olhando os monitores, apagando os quadros que saem da janela) → juntar → medir
  └─ corrida_solver.py (o que esta corrida e a do permanente têm em comum)

A areia nele:
  execucao/meio_gravado.py (cada quadro da janela pronto para os grãos, com ∂u/∂t) → meio_disco.py
    → trajetoria_no_tempo.py (os grãos de quadro em quadro; os instantes de partida; quem chega ao fim da janela volta ao começo)
         → erro_da_janela.py (o pico em dez pedaços da janela) → resultado_areia.py
```

- Desligado, que é como uma análise começa, nada disto entra na conta: o permanente e a erosão nele ficam ao bit como eram.
- O que decide o fim (o começo que nunca conta, a janela, o erro) não muda o escoamento: com outros valores a mesma corrida continua. O que o muda (o Courant, as voltas, a duração de um quadro) está na impressão digital.
- Os quadros contam-se por um número inteiro, e o instante é o número vezes a duração: nenhuma soma de passos entra no nome deles.
- Um permanente novo apaga o escoamento no tempo, e um escoamento no tempo novo ou continuado apaga a erosão feita nele. O registro da erosão diz de que escoamento ela é.
- As réguas usam um solver imitado (`tests/solver_no_tempo.py`), que escreve os mesmos arquivos; o de verdade entra em `tests/unit/test_tempo_de_verdade.py`, contra a solução exata da partida de um tubo.

## O fluido que se comprime no CFD (`core/cfd/`) — a etapa F5 do plano, segunda parte (D-2026-12-24-3)

```
CasoEscoamento.fluido = «compressivel» + a pressão e a temperatura da entrada + os calores específicos
  └─ mistura_compressivel.py (a equação de estado, a energia, o som, a vazão que cabe numa área)
       ├─ fluido.py (a mistura da análise, o que se recusa, o Mach do lugar mais estreito)
       └─ em_uma_dimensao.py (o tubo com atrito e a área que muda, da entrada à saída)
            └─ partida_compressivel.py (de onde a simulação parte, a pressão do som na saída, os avisos)
  escrita_escoamento.py ── contorno.py + numerica_compressivel.py (o permanente: o gás, a energia, a relaxação da densidade)
  escrita_tempo.py ─────── numerica_compressivel_no_tempo.py (no tempo: a saída que deixa o som sair)
  monitores.py, convergencia.py (a pressão da entrada em Pa, a da saída, a energia, a vazão que não passa)
  resultado_escoamento.py (a temperatura, o Mach, a densidade, a pressão da entrada contra a pedida)

A areia: execucao/meio_gravado.py e simular_areia.py → meio_do_grao.py (ρ de cada célula) → trajetoria.py (ρ no lugar do grão)
```

- A densidade constante é como toda análise começa, e com ela os arquivos do solver, a impressão digital e a conta dos grãos são os de antes.
- A pressão gravada pelo solver é a absoluta, em Pa; a do fluido de densidade constante é p/ρ, contada da saída. Quem lê um campo pergunta a `Fluido.por_pressao` quantos Pa vale uma unidade dele.
- O programa manda na pressão da saída, e o que se cumpre é a da entrada. A vazão que não passa vê-se assim: a saída presa na velocidade do som e a entrada a subir.
- As réguas usam o solver imitado de sempre; o de verdade entra em `tests/unit/test_compressivel_de_verdade.py`, contra o balanço de um tubo e um pulso de som.

## A sonda e o choke no CFD (`core/cfd/`) — a etapa F5 do plano, da terceira à quinta parte (D-2026-12-24-4)

```
As medidas: haste.py (o cilindro cortado de uma sonda) · caso_choke.py (as do fabricante, a leitura estrita) → guarnicao.py (o choke de gaiola)
  └─ dominio.py (o corte) → projeto_malha.py (os tubos, e o que cada peça lhes pede)
       ├─ sonda/  projeto.py (onde a haste cabe) · forma.py · desenho.py (os pontos em volta dela) · coluna.py (as ligações) · tubo_sonda.py → malha_sonda.py
       └─ choke/  projeto.py · linhas.py · grades.py · discos.py · corpo.py · obturador.py · construtor.py (os blocos de células) → malha_choke.py
            └─ avulsas/malha_avulsas.py (a malha de tubos sem as células de umas caixas, e com as avulsas no lugar)
                 ├─ ordem_avulsas.py · parede_avulsas.py (que valor do disco é de que célula e de que face)
                 └─ sonda/paredes.py · choke/superficies.py (as paredes exatas) → avulsas/meio_avulsas.py, choke/meio_choke.py (o que o grão encontra)
livre/ (qualquer malha de células dadas pelas faces): poliedros.py · dos_hexaedros.py · tetraedros.py · pilhas.py · gauss.py · medidas.py · meio.py
hexaedros.py (as células de oito pontos) · fatia.py · retalho.py (o que um plano corta das avulsas, para os desenhos)
erosao_na_ponta.py (a perda média na face da ponta, a captura) · erosao_por_parte.py (a de cada parte de um choke)
desenho_haste.py · desenho_choke.py (os dois nos desenhos do corte)
```

- Uma malha sem sonda e sem choke é a de antes, ao bit: a impressão digital não muda, e o que se calculou vale.
- O gerador de blocos do solver não entra numa malha com avulsas: o programa grava as faces e os donos, na ordem que o solver pede, e o verificador confere-a como às outras.
- Quem lê um campo do disco pergunta à malha de quem é cada valor: as células dos tubos têm estação e lugar na seção; as avulsas vêm por último, na ordem do programa.
- Uma quina de uma haste ou de um choke separa duas paredes lisas (os PEDAÇOS); o grão usa a normal da parede em que bate. A média num disco conta o que está a um raio do ponto,
  no espaço: perto de uma quina, ela apanha também a parede vizinha.
- Num choke, o lugar mais estreito é a área aberta das janelas (`guarnicao.py`): o Mach, a turbulência e a vazão que cabe contam com ela, e o tempo de atravessar o corpo sai do volume dele.
- As réguas: `tests/unit/test_cfd_haste.py`, `test_cfd_sonda.py`, `test_cfd_grao_na_sonda.py`, `test_cfd_livre.py`, `test_cfd_choke.py`, `test_cfd_choke_compressivel.py`, `test_cfd_grao_no_choke.py`, `test_componente_3d.py`, e na tela `test_janela_cfd_sonda.py` e
  `test_janela_cfd_choke.py`.

## Os valores suaves e as equações do usuário (`core/geometria/`, `core/equacoes/`, `core/cfd/variaveis/`) — a etapa F6 do plano (D-2026-12-25-2 e -3)

```
suave.py (o valor em cada canto da malha, a média das células com o peso do inverso da área; o do centro de cada célula não muda) · faixa.py (linear ou logarítmica)
  ├─ core/cfd/no_corte.py (onde o plano corta as células fora do centro: o campo do espaço, em cada ponto do corte) ── faces_no_papel.py (os pedaços, com o ponto de cada um)
  └─ core/cfd/papel_campo.py (o papel de um campo dado por célula: o corte, a seção) → desenho_campos.py · instantes_corte.py · desenho_equacao.py

core/equacoes/ (não sabe o que é um tubo)
  sintaxe.py (o texto → a árvore; um leitor próprio, nada se executa) → tipos.py (a dimensão, vetor ou número, em que lugares tem valor) → avaliar.py (o valor, no SI)
       ├─ unidades.py (a dimensão: os expoentes de kg, m, s e K) · catalogo.py (os nomes e as funções) · erros.py (o motivo e o pedaço errado)
       └─ equacao.py (as que se guardam na análise)
core/cfd/variaveis/ (quem traz os dados)
  catalogo_cfd.py (que variáveis uma análise tem) · exemplos.py (15 prontas)
  campos_lidos.py + malha_lida.py (os arquivos do solver, as medidas, o gradiente) → no_permanente.py · nos_instantes.py · nas_curvas.py · no_papel.py (só os pontos que um desenho mostra)
  → core/cfd/numero_equacao.py (um número) · desenho_equacao.py (em cores) · gui/graficos/equacao_cfd.py (uma curva)
```

- Os valores suaves são do DESENHO. As tabelas de resultados, os gráficos e as equações usam os valores calculados, um por célula. A legenda também, menos onde o plano corta as células fora do centro (a seção da carcaça, o corpo de um choke): ali diz o menor
  e o maior do que se desenha.
- Uma equação confere-se inteira antes de se calcular: a escrita, as unidades e os lugares em que tem valor. O que está errado sai com o pedaço do texto em que está.
- O gradiente é o dos mínimos quadrados nas células vizinhas, exato num campo que varia em linha reta em qualquer malha. O solver tem outro, e a tensão na parede que ele grava é a dele.
- As réguas: `tests/unit/test_suave.py`, `test_cfd_no_corte.py`, `test_faixa_de_cores.py`, `test_equacoes.py`, `test_equacoes_cfd.py`, `test_numero_equacao.py`, `test_cfd_desenho_equacao.py`, e na tela `test_janela_cores_campo.py` e `test_janela_equacoes.py`.

## A parede que recua (`core/cfd/`, `execucao/`) — a etapa F6 do plano (D-2026-12-25-4)

```
Erosão gravada (a da F4) + CasoRecuo (caso_recuo.py: o horizonte, as etapas ou o passo, a espessura, a leitura estrita)
  └─ recuo.py (a taxa de cada face, a duração da etapa, o metal que resta, o furo, o erro das etapas, a história)
       ├─ deformacao.py (para onde vai cada ponto da parede; a malha deslocada, com a impressão digital dela) → molas.py (os pontos de dentro)
       ├─ profundidade.py (a distância até à parede de projeto) · solido.py (o metal entre os dois lados de uma peça)
       └─ meio_gasto.py (o que o grão encontra numa malha gasta, com células torcidas)
  recuo_disco.py (o registro da pasta) · conferencia_recuo.py (os avisos, a vida sem o recuo)
  parede_no_tempo.py (a parede em cada instante) → desenho_recuo.py (a cova em dois cortes, a parede em 3D) · gui/graficos/recuo_cfd.py

execucao/recuar.py: a etapa 1 é a própria análise → mover a parede → caso_inteiro.py (a malha, o escoamento, o tempo, a areia) na geometria nova → outra etapa, ou o fim
```

- A malha de uma etapa tem as mesmas células da de projeto, com os mesmos números: um ponto da parede segue-se do começo ao fim, e o escoamento de uma etapa parte do da anterior.
- As molas são do programa: a mesma parede dá a mesma malha, e uma conta parada e continuada dá os números de uma que não parou.
- A profundidade tem uma parte que a malha não mostra (`Avanco.falta`): ela conta no furo e nos números, e não nos desenhos.
- As réguas usam o solver imitado de sempre, que responde com a erosão que se pede; o de verdade entra em `tests/unit/test_recuo_de_verdade.py`. As outras: `test_cfd_recuo.py`, `test_cfd_parede_gasta.py`, `test_execucao_recuar.py`, `test_cfd_desenho_recuo.py`, e na tela `test_janela_cfd_recuo.py`.

## As camadas do duto flexível (`core/geometria/`) — a etapa F7 do plano, primeira parte (D-2026-12-25-5)

```
camadas/dados.py (as formas de cada tipo de camada e o que se guarda delas, a leitura estrita)
  └─ camadas/medidas.py (as contas no diâmetro em que ela está: o enchimento, a folga, o passo) ── helice.py (n fios iguais num cilindro) · tira.py (o perfil da tira da carcaça)
       ├─ conferencia.py (o que as camadas dizem juntas, e os avisos) · numeros.py (o que se mostra de cada uma)
       └─ secoes.py (a forma de cada peça) → corte_camadas.py (a seção na aba Model) · camadas_3d.py (o duto descascado)
```

- Nenhuma medida tem valor sugerido, e nada disto entra na conta da erosão pelas fórmulas da norma.
- As réguas: `tests/unit/test_camadas_do_flexivel.py`, `test_camadas_desenhos.py`, e na tela `test_janela_camada.py`.

## A carcaça exata no CFD (`core/cfd/`) — a etapa F7 do plano, segunda parte (D-2026-12-25-6)

```
CasoCarcaca (caso_carcaca.py: a tira, o passo em alguns lugares, o lado das faces, a leitura estrita), ou a camada do riser de base
  └─ carcaca/no_duto.py (o que as entradas pedem) ── passo.py (o passo ao longo do duto) · projeto.py (os tamanhos, a caixa em que ela entra)
       ├─ linha.py (o que o fluido molha de uma tira, em arcos e retas) → vao.py (a boca e o canto do vão) → molde.py (as células do corte de um passo)
       │    → enrolado.py (o corte em hélice, no lugar dos anéis de fora do tubo) → lugar.py (cada ponto, numa linha de centro qualquer; a folga em toda a volta)
       └─ malha_carcaca.py (a malha do domínio, uma das de avulsas/) ── livre/costura.py (as faces, com os prismas e as faces cortadas pela diagonal)
            ├─ ordem_carcaca.py · parede_carcaca.py (de que célula e de que face é cada valor, e em que parte da tira)
            ├─ paredes.py → meio_carcaca.py (a tira exata que o grão encontra: a altura e a normal)
            └─ retalhos.py (o corte pelo eixo e a seção, para os desenhos) · tiras_no_plano.py (a parede exata e o metal da tira no plano do desenho; nada disto entra na malha)
  carcaca/disco_do_duto.py (a maior erosão num disco de um décimo do diâmetro) → fator.py (o fator de geometria que o CFD dá)
```

- Sem a carcaça exata a malha é a de antes, ao bit: a impressão digital não muda, e o que se calculou vale.
- Cada tira é rígida e acompanha a linha de centro. Quem muda numa curva é o vão, e uma folga fora do que o intertravamento deixa recusa a malha.
- As paredes que fecham o vão nas duas pontas não são do duto: ficam fora do alvo, fora do y⁺ e fora do contorno das tiras nos desenhos.
- A posição e a normal exatas de um ponto da parede saem da mesma linha que faz a malha; as réguas comparam-nas com uma hélice feita à parte (`tests/carcaca_util.py`).
- As réguas: `tests/unit/test_cfd_carcaca.py`, `test_cfd_grao_na_carcaca.py`, `test_cfd_carcaca_desenhos.py`, `test_cfd_tiras_no_plano.py`, e na tela `test_janela_cfd_carcaca.py`.

## A areia e a erosão do CFD (`core/cfd/`, `execucao/`) — a etapa F4 do plano (D-2026-12-23-2) e o ricochete (D-2026-12-24-1)

```
Escoamento gravado (o da F3) + CasoAreia (caso_areia.py: as entradas da areia, a leitura estrita)
  └─ injecao_areia.py (de onde cada partícula parte: Halton, a vazão de cada face da entrada, a normal dos diâmetros)
       └─ lancamento.py ── gravidade.py (para onde é o chão)
            (da análise à conta das trajetórias: a física, os grãos, a impressão digital dos choques)
  tetraedros.py (cada célula cortada em doze: onde está o grão, por que face ele sai)
    └─ meio_do_grao.py (o que ele encontra em cada ponto: a velocidade, a turbulência, a aceleração, a altura em cima da parede)
         ├─ quinas.py (onde a parede tem uma quina viva: as bocas de um cone, os pés de um cordão, as esquadrias de um tê)
         ├─ aceleracao.py (a aceleração do fluido, u·∇u, com a virada da quina no lugar certo)
         └─ meio_disco.py (o meio em arquivos que todos os processos abrem)
  trajetoria.py (o caminho de cada grão, da entrada até sair, com todos os choques)
    ├─ ricochete.py (com que velocidade ele volta da parede: três modelos e a aspereza)
    ├─ sorteio.py (o gerador de números sorteados, um contador por grão)
    ├─ flutuacao.py (a parte sorteada da velocidade do fluido: a equação de Langevin normalizada, com o passo exato)
    └─ impactos.py (os choques, cada um com a face da malha, e por onde cada grão entra no alvo; superficie.py: a parede em faces)
       → erosao_impacto.py (o que cada choque tira, com core/dnv/) → disco_erosao.py (a média no disco e o erro estatístico)
            → pontos_erosao.py (os pontos de maior erosão) · estudo_particulas.py (quando o pico assentou)
            · areia_no_fundo.py (quanto da areia chega ao alvo pelo fundo do tubo)
            → resultado_areia.py (tudo junto, o mapa, os avisos) → erosao_disco.py (o registro da pasta)
  estudo_malha.py (as malhas mais grossas, Roache) · conferencia_erosao.py (os avisos da erosão com o estudo)
  trajetorias.py (os caminhos) · cena_erosao.py (os desenhos em 3D) · vista_do_pico.py (de que lado se vê o pico de um choke)

execucao/simular_areia.py: semear → lançar (olhando quantas saíram) → medir → outra rodada, ou os caminhos
  └─ levar_graos.py (os grãos divididos por vários processos do Python, cada um com a conta de trajetoria.py)
execucao/estudar_malha.py: em cada malha mais grossa, a cadeia inteira: gerar_malha → simular → simular_areia
```

- As partículas de uma rodada são as seguintes da mesma sequência: juntar rodadas é ter lançado todas de uma vez, e a metade delas é o
  estudo do número de partículas.
- Os choques ficam no disco; o que se mede deles, não os muda. Duas impressões digitais separam as duas coisas: a dos choques
  (`lancamento.impressao`) e a da medida (`resultado_areia.impressao`: o material e o disco).
- O registro diz de que escoamento a erosão é. Um escoamento novo a apaga (`simular.py`); uma cópia que não bate não vale (`estado.py`).
- O solver faz a malha e o escoamento, e não leva a areia: a conta das trajetórias é do programa, em numpy, sem compilar nada no computador de
  quem usa. Ele serve de conferência dela (`tests/unit/test_areia_de_verdade.py`), com o ricochete constante, que ele também tem.
- O caminho de um grão é o mesmo ao bit, sejam quantos forem os processos e os grãos que vão junto: cada sorteio sai do número do grão e do da vez
  (`sorteio.py`), e não de uma fila. Rodar de novo dá o mesmo resultado.
- Os processos leem o meio dos mesmos arquivos (`meio_disco.py`): a memória não cresce com o número deles. A pasta deles só existe enquanto os
  grãos correm, e uma que ficou de uma corrida interrompida sai na seguinte (`pastas.apagar_conta_da_areia`).
- Um grão que escorrega encostado na parede não bate: o contato depois de um salto mais baixo que o vão entre a parede lisa e a face plana da malha
  não é um choque (`trajetoria.py`). Nenhum critério de tempo entra aí: o número de choques não depende do passo.
- As malhas mais grossas do estudo ficam em pastas ao lado da do caso (`.mesh2`, `.mesh3`), e o que já acabou nelas aproveita-se.
- As trajetórias conferem-se contra contas à mão (`tests/unit/test_cfd_trajetoria.py`, `test_cfd_meio_do_grao.py`) e contra o solver de verdade
  (`tests/unit/test_areia_de_verdade.py`); a corrida, com um escoamento imitado (`tests/areia_imitada.py`).

## O pacote do Windows (`instalador/`) (D-2026-12-26-4)

`py -3.14 -m instalador.montar`, na raiz e num Windows de 64 bits, faz tudo: `build/` guarda o que se baixou e o que se montou, e `dist/` o instalador e o sha256 dele.

| arquivo | o que faz |
|---|---|
| `montar.py` | a sequência: o ambiente do Python só da montagem, o PyInstaller, o solver, as licenças, o Inno Setup |
| `requisitos.txt`, `requisitos_montagem.txt` | as versões exatas das bibliotecas do pacote e das ferramentas |
| `erosion_rate.spec`, `entrada.py`, `entrada_graos.py` | a receita do PyInstaller: uma pasta com dois executáveis, o do programa e o que leva os grãos, que `execucao/levar_graos.py` abre no lugar do `python -m` |
| `solver.py`, `solver.json` | a parte do solver, tirada do instalador oficial e conferida arquivo a arquivo |
| `licencas.py` | os textos das licenças das bibliotecas |
| `erosion_rate.iss`, `antes_<língua>.rtf` | o instalador e o desinstalador, em três línguas |
| `sem_cfg.py` | tira dos dois executáveis o pedido do Control Flow Guard, que o PyInstaller traz ligado e que vale também para o driver da placa de vídeo (D-2026-12-27-5) |
| `prova.py` | a prova do programa empacotado (`ErosionRate.exe --self-test <pasta>`): as telas, os gráficos, quem desenha a vista 3D, o solver e a areia |
| `ensaio.py` | o ensaio do instalador: instala, prova, abre, desinstala e confere que nada ficou |

- **Dentro do pacote os arquivos ficam nos mesmos lugares que no repositório**, debaixo de `_internal`: o código acha-os por `Path(__file__)`, empacotado ou não. Um arquivo novo que o programa leia entra na lista `LIDOS` do `.spec` e na `_arquivos` da prova; `tests/unit/test_pacote.py` cai quando as duas não batem.
- **Uma biblioteca que muda de versão** muda em `requisitos.txt` e em `THIRD_PARTY_NOTICES.txt`, e pede a suíte inteira no Windows. A régua confere as duas listas.
- Empacotado, `sys.executable` é o programa, e não um python: nada pode abrir outro processo com `-m`.

## Os portões (o fluxo de uma mudança)

```
Discovery (read-only, passo #0 contra o oráculo) → aprovação do dono → o selo (a previsão, em arquivo)
→ a medição «antes» → a mudança (uma correção por commit) → R3 (as réguas nomeadas) → a catraca
→ a suíte sem os pesados (pelo vigia) → a isca (a régua cai) → o commit LOCAL → … → a suíte INTEIRA
→ os docs → o roteiro de UI → o RESULTADO do dono → o push gate (o dono: a varredura, o acervo,
a catraca e a suíte inteira, de novo, antes do push)
```

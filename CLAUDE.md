# Erosion Rate — o estado vigente e as convenções

> Este arquivo diz **como o projeto está HOJE**. Ele não é fonte de número nem de narrativa.
> Onde mora a verdade: **CLAUDE.md** = estado e convenções · **remember.md** = as armadilhas e as regras do topo ·
> **docs/DECISOES.md** = as decisões (não se re-litiga) · **BUGS.md** = o inventário bruto dos achados ·
> **docs/MAPA_DEBITOS.md** = os débitos abertos, com classe e data · **docs/sessions/** = os números e a narrativa
> de cada sessão · **docs/handoffs/** = o ponteiro de retomada (o mais recente) · **docs/prompts/** = o texto de
> cada prompt executado. **Em conflito, o git e o código vencem este texto.**

## O que é

Calcula a taxa de erosão por partículas de areia em componentes de tubulação (tubo reto, solda, curva, tê cego, redução, sonda intrusiva, carcaça de duto flexível e galeria de choke) segundo a DNV-RP-O501, em português, inglês e espanhol.

O oráculo do domínio — o topo da hierarquia (o dado medido > a referência externa > a literatura):
os casos de validação medidos da DNV-RP-O501 Apêndice E (ensaios de erosão em escala real e reduzida) e o exemplo de cálculo da seção 4.7 da norma

## Como rodar (por extenso)

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.venv/Scripts/python.exe -m gui.main
.venv/Scripts/python.exe scripts/roda_suite.py completo --saida arquivos/vigia/manual
.venv/Scripts/python.exe scripts/catraca.py verificar
.venv/Scripts/python.exe scripts/varredura.py --repositorio
```

(no Linux e no macOS, `.venv/bin/python` no lugar de `.venv/Scripts/python.exe`)

O instalador do Windows: `py -3.14 -m instalador.montar`; um lançamento, passo a passo: `docs/LANCAMENTO.md`.

## A árvore

`docs/ARQUITETURA.md` — as camadas, onde cada peça entra e as regras das janelas.

## As convenções

- Commits **locais**; o push é do dono, pelo `scripts/push_gate.ps1`, **depois** do RESULTADO do roteiro de UI.
- Só o dono altera o repositório: pull requests de fora não se aceitam. Os erros chegam pelo formulário (`.github/ISSUE_TEMPLATE/`, as três
  línguas com os mesmos campos) e consertam-se numa revisão (D-2026-12-27-3).
- Conventional Commits em inglês; uma correção de física por commit; `git add` arquivo a arquivo (⛔ `-A`, `-f`);
  `git --no-pager`; ⛔ `Co-Authored-By` nos commits.
- ⛔ revisores automáticos e buscadores de documentação que enviam o fonte ou as consultas para a nuvem.
- ⛔ nome de produto comercial no código, na tela e no GitHub — cita-se a literatura original (a lista que a
  varredura acusa mora fora do git, em `arquivos/NOMES_PROIBIDOS.txt`). A exceção, por palavra do dono: a Anthropic e o Claude
  nos agradecimentos do `REFERENCES.md`, com o aviso de que não há endosso (D-2026-12-27-2).
- UTF-8 sem BOM, LF (o `.gitattributes` garante); `.ps1` só com ASCII.
- Toda corrida de suíte pelo vigia (`scripts/roda_suite.py`); a catraca antes de cada commit de código.
- `arquivos/` é ignorada INTEIRA pelo git (D-2026-12-27-2): os oráculos, os pacotes de referência, as medições `arquivos/AAMMDD_*.py` e as saídas.
- ⛔ a norma (o PDF licenciado da DNV-RP-O501, as figuras, o texto copiado) no repositório: ela mora em
  `arquivos/fontes/`; o código cita a secção e o número da equação.
- Texto de tela só em `idiomas/` (pt, en, es; uma chave, três línguas — D-2026-12-17-4); o domínio devolve chaves.
- ⛔ «DNV» ou «O501» em texto de tela (D-2026-12-18-2): a tela diz «a referência de cálculo»; a referência e o aviso
  de independência moram no README.
- O nome do solver do CFD só nos lugares da D-2026-12-22-4 (leitura 13), da D-2026-12-26-4 (leitura 6) e nos agradecimentos do `REFERENCES.md` (D-2026-12-27-2), sempre com o aviso de que não há endosso; nada no código é
  de um computador só (a instalação e a pasta dos casos acham-se ou escolhem-se na tela).
- As equações dos manuais na forma que o GitHub desenha (D-2026-12-27-4, `scripts/manual_equacoes.py`): ⛔ `$…$`, `$$…$$`, `\tag`, `\mathbf`; uma mudança nelas vê-se na página dele, num navegador.
- Cada equação no docstring com o número dela na norma; leitura de ambiguidade da norma só por decisão (D-2026-12-17-2).
- ⛔ exportar `QT_QPA_PLATFORM` no shell: anula a tela declarada das réguas (o conftest e o arnês a definem).

## A versão do modelo

`MODEL_VERSION` = **2** (`core/versao_modelo.py`; a catraca em `tests/baselines/gates/catraca.json`; a referência
roda os casos do acervo `tests/baselines/fixture/casos_dnv.json` — D-2026-12-17-3). Uma referência por sistema
(D-2026-12-17-5): o Linux em `catraca_referencia.txt`, os outros em `catraca_referencia_<sistema>.txt`; um sistema
pendente registra-se com `python scripts/catraca.py registrar --plataforma` (só diferença de último bit passa).

## Última sessão

2026-12-18 — a persistência completa (gravação atômica, leitura estrita, pergunta antes de descartar, ícones), a
janela de erosão no tamanho do print do dono (D-2026-12-18-1) e o nome da norma fora da tela (D-2026-12-18-2)
(`docs/handoffs/HANDOFF_2026-12-18_persistencia.md`); por cima dela, a fase 1 da janela principal: o desenho cotado
do componente (`core/geometria/`, `gui/desenhos/`) e os gráficos de sensibilidade, vida e F(α)
(`core/dnv/sensibilidade.py`, `core/dnv/vida.py`, `gui/graficos/`) (`docs/handoffs/HANDOFF_2026-12-18_fase1.md`);
por cima, a fase 2: a janela da abertura mínima de choke (`gui/dialogs/choke.py`) e o gráfico do programa contra
os ensaios medidos do Apêndice E (`core/dnv/validacao.py`, `gui/graficos/validacao.py`; os medidos no acervo pela
D-2026-12-18-3); os dois ajustes dos prints do dono: as caixas de escolha que não cortam o texto
(`CaixaEscolha`, `RolagemVertical`) e a regra C″ da janela de erosão (D-2026-12-18-4, BUGS.md §8)
(`docs/handoffs/HANDOFF_2026-12-18_fase2.md`); por cima, a estrutura das análises (D-2026-12-18-5): cada cálculo é
uma análise do projeto em cadeia (`core/analises.py`, o registro de tipos; o arquivo no formato 2, o 1 migra ao
abrir), a árvore com o menu Edit, o Properties (`gui/widgets/propriedades.py`) e o Messages numa lista só
(`gui/widgets/mensagens.py`), os números de aviso em repr (BUGS.md §10) (`docs/handoffs/HANDOFF_2026-12-18_estrutura.md`;
publicada pelo dono, GitHub `d164d07`); por cima, os ajustes do print da estrutura: as larguras das colunas medidas
pelo programa (`gui/widgets/colunas.py`) e as linhas do Messages guardadas como chave e campos, que trocam de língua
(`gui/widgets/textos.py`) (BUGS.md §11, `docs/handoffs/HANDOFF_2026-12-18_ajustes_estrutura.md`; publicados, GitHub
`2daa84d`); por cima, a fase 3: a rota de produção e anular como o primeiro tipo novo de análise, com base numa
análise de erosão (`core/geometria/rota.py`, `core/dnv/rota.py`, `core/geometria/isometrico.py`,
`gui/dialogs/rota.py`), o isométrico colorido na Model e as barras na Charts, as leituras W5 da D-2026-12-18-6, e o
Properties que não corta valor longo (BUGS.md §12, `docs/handoffs/HANDOFF_2026-12-18_fase3.md`; publicada, GitHub
`60ce545`); por cima, os ajustes do desenho da rota pedidos no roteiro da fase 3 (D-2026-12-18-7): a entrada e a
saída marcadas, o botão Reverse flow, os textos e as linhas de cota arrastáveis presos ao ponto, o arranjo guardado
em `Analise.desenho` fora das entradas (`core/geometria/arranjo.py`, `TextoMovel` e `CotaMovel` em
`gui/desenhos/cena.py`) e o Reset layout (BUGS.md §13, `docs/handoffs/HANDOFF_2026-12-18_desenho_rota.md`;
publicado, GitHub `4514532`; os nós que não se arrastam confirmados pelo dono); 2026-12-19 — por cima, a fase 4: o
riser flexível como o segundo tipo novo de análise, com base numa análise de erosão do flexível (D-2026-12-19-1: o
MBR de projeto por padrão, o raio local do perfil só com a caixa marcada), o perfil por pontos (o raio pelos três
pontos) ou pela catenária estática (`core/geometria/curvatura.py`, `catenaria.py`, `riser.py`, `pontos_csv.py`,
`desenho_riser.py`, `core/dnv/riser.py`, `gui/dialogs/riser.py`), o perfil e a seção na Model, R(s) e E_L,y(s) na
Charts (BUGS.md §14, `docs/handoffs/HANDOFF_2026-12-19_fase4.md`); por cima, depois do roteiro da fase 4 todo OK
(as cinco leituras confirmadas), os gráficos de caso no riser (D-2026-12-19-2): a sensibilidade, a vida e o F(α)
com o caso que governa (`ResultadoRiser.caso_governante`), e o controle de casas decimais marcado para a fase 5
(BUGS.md §15, `docs/handoffs/HANDOFF_2026-12-19_graficos_riser.md`); por cima, a caixa Chart só com os gráficos que
valem para a análise selecionada (D-2026-12-19-3, `POR_SELECAO` em `gui/graficos/painel.py`; BUGS.md §16,
`docs/handoffs/HANDOFF_2026-12-19_lista_graficos.md`; publicada, GitHub `51c69b5`); por cima, a fase 5: as casas
decimais da tela (D-2026-12-19-4: View → Decimal places, 3 por padrão, o exato na dica e no Copy; `idiomas/numeros.py`,
`gui/widgets/celulas.py`; BUGS.md §17) e a vista 3D da rota e do riser na aba Model (D-2026-12-19-5:
`core/geometria/malha3d.py`, `cena3d.py`, `gui/vista3d/vista3d.py` com pyqtgraph.opengl; BUGS.md §18), o que fecha
as cinco fases do plano da janela principal (`docs/handoffs/HANDOFF_2026-12-19_fase5.md`); o roteiro todo OK, as
14 leituras das D-2026-12-19-4 e -5 confirmadas, e a régua da altura da aba Model que caiu uma vez no ensaio do push
(BUGS.md §19, `docs/handoffs/HANDOFF_2026-12-19_fase5_push.md`; publicada, GitHub `82b426a`); por cima, a seção do
riser pela especificação de dutos flexíveis (D-2026-12-19-6: os tipos de camada, a família II ou III com a pilha
típica e a conferência da pilha em `core/geometria/secao_flexivel.py`; a cópia licenciada em `arquivos/fontes/`;
BUGS.md §20), os parâmetros da aba Charts gravados com cada análise (D-2026-12-19-7, `Analise.graficos`,
`core/parametros_graficos.py`; BUGS.md §21) e o zoom do desenho 2D que fica ao mudar de tamanho (D-2026-12-19-8,
`VistaDesenho.ajustada`; BUGS.md §22), o que fecha `FLEX-ESPECIFICACAO`, `GRAF-PARAMETROS-PROJETO` e
`DES-ZOOM-REDIMENSIONAR`; e, do print do dono no roteiro, o desenho 2D que não empurra mais a legenda para fora da
vista depois da vista 3D (BUGS.md §23) (`docs/handoffs/HANDOFF_2026-12-19_camadas.md`; os dois
roteiros todos OK, as 19 leituras das D-2026-12-19-6 a -8 confirmadas; publicada pelo dono, GitHub `ddbb6f8`); por
cima, a abertura mínima de choke nas abas Model e Charts (D-2026-12-19-9, BUGS.md §24): antes as duas diziam
«nenhuma análise de erosão selecionada» com o choke selecionado; agora o corte esquemático e a vista 3D de um choke
de gaiola (`core/geometria/choke_corte.py`, `choke_3d.py`, `malha3d.setor_anular`), os gráficos «abertura mínima ×
V_c» e «V_c × queda de pressão» (`core/dnv/choke_graficos.py`, `gui/graficos/choke.py`) e o tipo sem desenho nem
gráfico que diz qual é (`docs/handoffs/HANDOFF_2026-12-19_choke.md`; o roteiro todo OK, as 8
leituras da D-2026-12-19-9 confirmadas; publicada pelo dono, GitHub `2a2ab46`); por cima, os manuais em português
(D-2026-12-19-10, etapa 1): o do usuário e o técnico em `docs/manual/pt/`, o índice `docs/manual/MANUAL.md`, o
projeto de exemplo, os desenhos e os gráficos SVG e as capturas PNG gerados por `scripts/manual_figuras.py`, a régua
`tests/unit/test_manuais.py`; e o desenho exportado em SVG e PDF com os textos das cotas, sem texto cortado na
borda (BUGS.md §25, `VistaModelo.area_exportada`); por cima, os manuais em Word e em PDF (D-2026-12-19-11): o
.docx com cada equação nativa do Word e o PDF pelo XeLaTeX, gerados do Markdown por `scripts/manual_word.py` (só na
nuvem ou no Linux) e conferidos pela régua (`docs/handoffs/HANDOFF_2026-12-19_manuais.md`; o roteiro todo OK, as 8
leituras das D-2026-12-19-10 e -11 confirmadas); 2026-12-20 — o ensaio do push caiu no Windows em 2 réguas do PDF
exportado: lá o processo das réguas não tem fonte (BUGS.md §26); a régua exporta o PDF na plataforma nativa num
processo à parte; e o pedido do dono de organizar os manuais no estilo das Diretivas ISO/IEC, Parte 2
(D-2026-12-20-1, `MANUAIS-ORGANIZACAO`), junto com o inglês e o menu Help na etapa 2 (`MANUAIS-EN`)
(`docs/handoffs/HANDOFF_2026-12-20_fonte_windows.md`; publicada pelo dono, GitHub `84ee49d`); por cima, os manuais
em português na organização ISO (D-2026-12-20-2, fecha `MANUAIS-ORGANIZACAO`): a edição 2, as seções do padrão, cada
figura, tabela e fórmula numerada e citada, o cabeçalho de página no Word e no PDF, a régua da organização; as
capturas corrigidas pelo print do dono e os diagramas do técnico como mapas mentais; e as linhas do SVG exportado
na escala do desenho, que sumiam no Word e no PDF (`gui/desenhos/svg_traco.py`, BUGS.md §27)
(`docs/handoffs/HANDOFF_2026-12-20_manuais_iso.md`; o roteiro todo OK, as 8 leituras das D-2026-12-20-1 e -2
confirmadas; publicada, GitHub `e1a48d6`); por cima, os manuais em inglês (D-2026-12-20-3, fecha `MANUAIS-EN`):
`docs/manual/en/` na mesma organização ISO, com as figuras e as capturas da tela em inglês e a régua que confere o
inglês contra o português (BUGS.md §28); e o menu Help → User manual / Technical manual, que abre o PDF na língua da
tela (`gui/ajuda.py`; o espanhol abre o inglês) (`docs/handoffs/HANDOFF_2026-12-20_manuais_en.md`; o roteiro todo OK,
as 5 leituras da D-2026-12-20-3 confirmadas; publicada pelo dono, GitHub `91e8122`); 2026-12-21 — por cima, oito débitos
fechados numa sessão («ok, conseguimos fechar os debitos de uma vez?»; ficam 6 abertos): as caixas numéricas que
guardam o número digitado inteiro e recusam à vista o que não é número, e o OK que não perde uma entrada recusada, a
regra I (D-2026-12-21-1, `gui/widgets/caixa_numerica.py`, BUGS.md §29); quatro análises novas, que entram por uma
definição em `gui/tipos/registro.py`: a vazão de areia pela sonda e o ensaio de material (D-2026-12-21-2), a gestão de
areia (D-2026-12-21-3) e o diagnóstico de falha de choke (D-2026-12-21-4) (BUGS.md §33); a imagem da vista 3D e a fonte
do Windows nas réguas, a erosão que o programa não lê e a base que não some (D-2026-12-21-5, BUGS.md §30 a §32); os
manuais na edição 3 (pt) e 2 (en); e os desvios do Apêndice E revistos, sem conserto (BUGS.md §34)
(`docs/handoffs/HANDOFF_2026-12-21_debitos.md`; o roteiro todo OK e as 27 leituras confirmadas); por cima, a
reconferência dessas decisões a pedido do dono (D-2026-12-21-6, BUGS.md §35): 21 leituras se sustentam e 6 ganham aviso, nota ou nome certo (a sonda com F(α) = 1 na base, a carcaça contra a erosão tolerável
dela, a perda a 90° no ensaio), sem mudar conta nenhuma (`docs/handoffs/HANDOFF_2026-12-21_reconferencia.md`; o roteiro
todo OK, as 6 leituras confirmadas e a suíte do Windows com 792 passed + 2 skipped; publicada pelo dono, GitHub
`c99ff5f`); por cima, com a edição de 2007 da norma em `arquivos/fontes/`, mais quatro débitos fechados (ficam 2, os da
fase CFD): o material do usuário na análise de erosão, com o K e o n digitados ou os de uma análise de ensaio do projeto
(D-2026-12-21-7, `core/dnv/material_alvo.py`, BUGS.md §36), e a causa dos desvios E-3, E-4 e E-5 (D-2026-12-21-8,
`tests/unit/test_edicao_2007.py`, BUGS.md §37; nenhuma conta muda) (`docs/handoffs/HANDOFF_2026-12-21_material.md`; o
roteiro todo OK e a suíte do Windows com 895 passed + 2 skipped); 2026-12-22 — por cima, a verificação das dez respostas a
pedido do dono (D-2026-12-22-1, BUGS.md §38), sem mudar conta nenhuma: os avisos do tubo reto e da solda a jusante, cujas
equações são de tubo de aço com quartzo (`core/dnv/base_empirica.py`), o cavaco metálico só sobre aço ou sobre o material do
usuário, o ângulo do K também num frágil, a ρ_p conferida em todo componente, e a causa dita por tabela (a E-4 sai da F(α)
de 2007, com o caso 10 sem causa determinada; a E-5 é um indício); os manuais na edição 5 (pt) e 4 (en)
(`docs/handoffs/HANDOFF_2026-12-22_verificacao.md`; o roteiro todo OK, as 5 leituras confirmadas e a suíte do Windows com
927 passed + 2 skipped); por cima, a segunda verificação a pedido do dono (D-2026-12-22-2, BUGS.md §39), sem mudar conta
nenhuma: o aviso do tubo reto diz para que lado o número do aço erra com um material dúctil da biblioteca (K·U_p^n/ρ_t
contra os quatro aços) e diz que não o sabe com um frágil ou o do usuário; as curvas contra a velocidade da gestão de areia
e da sonda contam os pontos fora de uma faixa (`limites.fora_de_faixa`, `escala_escoamento.ponto`); e a F(α) de 2007 é a
causa mais provável da E-4, não a provada (`docs/handoffs/HANDOFF_2026-12-22_segunda.md`; o roteiro todo
OK, as 3 leituras confirmadas e a suíte do Windows com 938 passed + 2 skipped; publicada pelo dono, GitHub `ef1a165`); por
cima, a fase CFD, iniciada pelo dono («Vamos para fase do CFD»): a etapa F1, a preparação do CFD (D-2026-12-22-3,
`core/cfd/`, `gui/dialogs/cfd.py`, BUGS.md §40), sem simular nada e sem mudar conta nenhuma: os pontos quentes de uma rota, de
um riser ou de um componente em ordem, a linha de centro exata, os comprimentos antes e depois do alvo com a origem de cada
um, e o corte que não parte componente; os manuais na edição 6 (pt) e 5 (en) (`docs/handoffs/HANDOFF_2026-12-22_cfd_f1.md`; o
roteiro todo OK, as 9 leituras confirmadas e a suíte do Windows com 1064 passed + 2 skipped; publicada pelo
dono, GitHub `736f065`). A F0, a prova do solver no computador do dono, fechou no mesmo dia sem mexer no código: 12 medidas,
0 falhas, e a D1 fica nos executáveis nativos do Windows (o que ela ensinou para as etapas seguintes está no mesmo handoff); por
cima, a etapa F2, a malha (D-2026-12-22-4, BUGS.md §41), sem mudar conta nenhuma: a malha estruturada de tubo reto, curva, redução,
solda, tê cego, flexível e riser, com cada ponto calculado pelo programa na superfície exata (`core/cfd/projeto_malha.py`), gerada e
verificada pelo solver instalado no computador, sem terminal e em segundo plano (`execucao/`, uma camada nova sem interface), com os
desenhos dela na Model e a janela Tools → CFD environment… (`gui/dialogs/ambiente_cfd.py`); nada no código é de um computador só, e
um corte com sonda fica sem malha (`CFD-SONDA-MALHA`); os manuais na edição 7 (pt) e 6 (en)
(`docs/handoffs/HANDOFF_2026-12-22_cfd_f2.md`; o roteiro OK, as 13 leituras confirmadas e a suíte do Windows com
1451 passed + 7 skipped; publicada pelo dono, GitHub `5c02e00`); por cima, a etapa F3, o escoamento
(D-2026-12-23-1, BUGS.md §42), sem mudar número nenhum da erosão: a simulação permanente do fluido da análise de base na malha, com o
solver instalado, em paralelo e sem terminal (`execucao/simular.py`), a entrada que copia o escoamento de um plano adiante, a convergência
pelos resíduos e pelos monitores, parar, continuar e recomeçar, a saída que se alonga quando há refluxo, os campos em cores na Model, os
três gráficos na Charts e as conferências do resultado (`core/cfd/resultado_escoamento.py`); dois erros consertados, cada um num commit só
dele: um da F1 (a folga de 2 D depois do plano copiado, `FOLGA_D`) e um da F2 (a primeira célula no tubo mais largo do corte,
`camada_limite.py`); o arquivo que o Windows diz em uso (`core/disco.py`); a areia e a erosão por impacto ficam para a F4, e um escoamento
que oscila é o débito `CFD-ESCOAMENTO-NO-TEMPO`; os manuais na edição 8 (pt) e 7 (en) (`docs/handoffs/HANDOFF_2026-12-23_cfd_f3.md`; o roteiro
todo OK, as 16 leituras confirmadas e a suíte do Windows com 1772 passed + 12 skipped; publicada pelo dono, GitHub `decd439`); por cima, a
etapa F4, a areia e a erosão por impacto (D-2026-12-23-2, BUGS.md §43), sem mudar número nenhum que já existia: os grãos lançados no
escoamento calculado, em rodadas, até o pico assentar (`core/cfd/injecao_areia.py`, `execucao/simular_areia.py`), cada choque com a Eq. 3.1 e a
média num disco com o erro estatístico, os pontos de maior erosão, o estudo de malha automático (`execucao/estudar_malha.py`), o mapa e as
trajetórias em 3D, três gráficos e o relatório em PDF ou HTML (`gui/relatorio_cfd.py`); as duas restituições são entradas, com os valores da
norma no começo, e nada se ajusta aos ensaios; numa quina viva a aceleração do fluido é a do programa (`core/cfd/quinas.py`, `aceleracao.py`), com a
malha apertada junto das bocas de um cone, e um aviso diz quando a areia chega pelo fundo do tubo (`areia_no_fundo.py`); a comparação com os ensaios da
norma e de dois artigos, que passa do fator 2 e deixa o débito `CFD-RICOCHETE`; o escoamento de partida da F3 consertado num commit só dele; os manuais na edição 9 (pt) e 8 (en)
(`docs/handoffs/HANDOFF_2026-12-23_cfd_f4.md`; o roteiro todo OK, as 21 leituras confirmadas e a suíte do Windows com 2154 passed + 12
skipped; publicada pelo dono, GitHub `dbb2dde`); com ela, um
aviso novo na curva com gás leve e devagar, em que a fórmula da norma dá dezenas de vezes menos que ensaios publicados (D-2026-12-23-3, BUGS.md §44,
`core/dnv/parada_grao.py`; nenhuma conta muda; a leitura confirmada); 2026-12-24 — por cima, o ricochete medido (D-2026-12-24-1, BUGS.md §45, fecha
`CFD-RICOCHETE`), sem mudar número nenhum das fórmulas da norma: as trajetórias dos grãos são agora do programa, em numpy e em vários processos (`core/cfd/trajetoria.py`,
`meio_do_grao.py`, `execucao/levar_graos.py`), com três modelos de ricochete e a aspereza da parede (`core/cfd/ricochete.py`), o choque da superfície do grão na parede lisa e um
sorteio que é de cada grão (`sorteio.py`); o solver faz só a malha e o escoamento; três defeitos da F4 consertados (o espalhamento pela turbulência, o lugar do choque, a contagem da areia no
fundo); nos 14 ensaios medidos o CFD vai de 0.20 a 2.08 vezes o medido, sem ajustar nada; os manuais na edição 10 (pt) e 9 (en) (`docs/handoffs/HANDOFF_2026-12-24_ricochete.md`; o roteiro todo OK e as 11 leituras confirmadas); por cima, a etapa F5, primeira parte: o escoamento que muda no tempo (D-2026-12-24-2, BUGS.md §46, fecha
`CFD-ESCOAMENTO-NO-TEMPO`), desligado no começo e sem mudar número nenhum do que já existia: a simulação continua do permanente, no tempo, até as médias se saberem (`core/cfd/caso_tempo.py`,
`media_no_tempo.py`, `assentou_no_tempo.py`, `execucao/simular_tempo.py`), e a areia anda nos instantes gravados (`core/cfd/trajetoria_no_tempo.py`, `execucao/meio_gravado.py`), com o erro que vem do pedaço
simulado (`erro_da_janela.py`); no tê de perna cega de 0.2 D, em que o permanente não assenta, o pico da erosão cai quase quatro vezes; os manuais na edição 11 (pt) e 10 (en) (`docs/handoffs/HANDOFF_2026-12-24_cfd_tempo.md`; o roteiro todo OK e as 11 leituras confirmadas); por cima, a etapa F5, segunda parte: o fluido que se comprime (D-2026-12-24-3, BUGS.md §47), desligado no começo e sem mudar número nenhum do que já existia: a equação de estado
e a energia da mistura (`core/cfd/mistura_compressivel.py`), a conta em uma dimensão de onde a simulação parte e que diz quando a vazão não passa (`em_uma_dimensao.py`, `partida_compressivel.py`), a pressão que se cumpre
na entrada, a saída que deixa o som sair (`numerica_compressivel_no_tempo.py`) e a areia com a densidade do lugar de cada grão; na redução do exemplo, em que a densidade muda 10.8 %, a queda de pressão sobe 6.8 % e o pico da erosão fica dentro do acaso dos grãos; os manuais na edição 12 (pt) e 11 (en)
(`docs/handoffs/HANDOFF_2026-12-24_cfd_compressivel.md`; o roteiro todo OK e as 10 leituras confirmadas); por cima, o push dos três juntos recusado por uma régua no Windows, que achou um defeito do programa: um processo do solver podia continuar
depois do parar; consertado (`execucao/grupo_windows.py`, BUGS.md §48), sem mudar número nem tela (`docs/handoffs/HANDOFF_2026-12-24_parar_windows.md`; a suíte do Windows com 2453 passed + 12 skipped; os quatro publicados pelo dono, GitHub `b4bf8bb`); por cima, o fim da etapa F5 (D-2026-12-24-4, BUGS.md §49, fecha
`CFD-SONDA-MALHA` e `CHOKE-GEOMETRIA`), sem mudar número nenhum do que já existia: a haste de uma sonda intrusiva dentro da malha (`core/cfd/haste.py`, `core/cfd/sonda/`), com a perda média na face da ponta, que é o que ela mede; o choke de gaiola com as medidas do fabricante, sem valor sugerido
(`caso_choke.py`, `guarnicao.py`, `core/cfd/choke/`), sempre no tempo e com a erosão de cada parte; o que as duas malhas têm em comum (`core/cfd/avulsas/`, `core/cfd/livre/`); e a vista 3D de cada componente de uma análise de erosão (`core/geometria/componente_3d.py`); os manuais na edição 13 (pt) e 12 (en)
(`docs/handoffs/HANDOFF_2026-12-24_cfd_sonda_choke.md`; o roteiro todo OK, as 15 leituras confirmadas e a suíte do Windows com 2671 passed + 12 skipped; publicada pelo dono, GitHub `7b6b4dd`); 2026-12-25 — por cima, a etapa F6 (D-2026-12-25-1 a -4, BUGS.md §50, fecha
`NORMA-APENDICE-C`), sem mudar número nenhum do que já existia: a vista 3D com o mouse dos programas de engenharia, o giro completo e as vistas padrão (`core/geometria/camera3d.py`, `gui/vista3d/navegador.py`, `comandos.py`, `triade.py`); os campos do CFD em valores suaves, com a paleta do azul ao
vermelho (`core/geometria/suave.py`, `faixa.py`, `gui/desenhos/cores_campo.py`); as equações do usuário sobre os resultados, com as unidades conferidas (`core/equacoes/`, `core/cfd/variaveis/`, `gui/dialogs/equacoes.py`); e a parede que recua com a erosão, desligada no começo
(`core/cfd/recuo.py`, `deformacao.py`, `molas.py`, `execucao/recuar.py`, `gui/dialogs/cfd_recuo.py`); os manuais na edição 14 (pt) e 13 (en) (`docs/handoffs/HANDOFF_2026-12-25_f6.md`; o roteiro todo OK, as 31 leituras confirmadas e a suíte do Windows com 3154 passed + 12 skipped); por cima, a etapa F7 (D-2026-12-25-5 e -6, BUGS.md §51), sem mudar número nenhum do que já existia: cada camada do duto flexível com as medidas dela, sem valor sugerido, na seção, num corte e em 3D
(`core/geometria/camadas/`, `corte_camadas.py`, `camadas_3d.py`, `gui/dialogs/camada.py`); a carcaça exata na malha do CFD, desligada no começo: a tira intertravada em hélice, também numa curva, com o passo do usuário e a folga conferida (`core/cfd/carcaca/`, `caso_carcaca.py`, `gui/dialogs/cfd_carcaca.py`), a perda de
pressão dela, a erosão de cada parte da tira e o fator de geometria que o CFD dá; e dois defeitos publicados desde a F3, cada um consertado num commit só dele: o parar que se perdia enquanto o solver se carregava e a conferência da densidade que não seguia a pressão absoluta dada depois de simular; os manuais na edição 15 (pt) e 14 (en) (`docs/handoffs/HANDOFF_2026-12-25_f7.md`; os dois roteiros todos OK, as
57 leituras confirmadas e a suíte do Windows com 3379 passed + 12 skipped; as duas etapas publicadas pelo dono, GitHub `20441fd`). ⛔ A F8 não: «consegue fazer a F6 e F7, depois testamos tudo, mas fazer uma por vez, ok? Não fazer a F8 ainda.» 2026-12-26 — por cima, os acabamentos da primeira versão pública
(D-2026-12-26-2, BUGS.md §53, fecha `DES-ROTA-NUMEROS`, o último débito), sem mudar número nenhum: um conjunto só de ícones desenhado em código (`gui/icones/`), o About com a versão do programa (`gui/versao.py`, 1.0.0), a licença e os avisos de terceiros
(`gui/dialogs/sobre.py`), **File → Open example project** no lugar da janela-modelo, os textos dos desenhos que não se cobrem em 2D, em 3D e nos arquivos exportados (`core/geometria/lado_livre.py`), o Properties sem linha cortada, os botões da aba Model do mesmo tamanho, e um projeto simulado noutro computador que abre com os resultados válidos (`core/cfd/digital.py`); os manuais na edição 16 (pt) e
15 (en) (`docs/handoffs/HANDOFF_2026-12-26_acabamentos.md`; o roteiro todo OK e as 8 leituras confirmadas); por cima, a seção da carcaça e o choke (D-2026-12-26-1, BUGS.md §52): as cores suaves sem dentes, também onde o plano corta as células fora do centro (`core/geometria/suave.py`, `core/cfd/no_corte.py`), e a parede exata e o
metal da tira nos desenhos (`core/cfd/carcaca/tiras_no_plano.py`); e um defeito publicado com a F5, em que o escoamento no tempo do choke do exemplo tinha um jato de 300 m/s que nenhum fluido faz: as camadas do obturador já não apertam o jato, o aviso do Courant acima de 20 sai com qualquer fluido, e a energia do
fluido confere-se em qualquer simulação (`core/cfd/energia.py`); um choke já simulado simula-se de novo, e o do exemplo foi (`docs/handoffs/HANDOFF_2026-12-26_secao_choke.md`; o roteiro todo OK e as 9 leituras confirmadas); por cima, a licença e o instalador do Windows (D-2026-12-26-4, BUGS.md §54), sem mudar número nenhum: `LICENSE` (GPL
versão 3 ou posterior), `THIRD_PARTY_NOTICES.txt`, e `instalador/`, que monta, prova e ensaia um instalador com a parte do solver que o programa usa; o Microsoft MPI fica de fora e baixa-se do site dela; empacotado, o solver do pacote vem primeiro (`execucao/ambiente.py`) e a areia tem um executável dela
(`execucao/levar_graos.py`); os passos de um lançamento, `docs/LANCAMENTO.md` (`docs/handoffs/HANDOFF_2026-12-26_instalador.md`; o roteiro todo OK e as 6 leituras confirmadas); 2026-12-27 — por cima, a janela da areia num choke (D-2026-12-27-1, BUGS.md §55), sem mudar número nenhum: o pico do choke do exemplo muda 18 % de uma janela de 100 D/U para outra,
e o programa avisa agora abaixo de 300 (`JANELA_DO_CHOKE`, `core/cfd/caso_tempo.py`) (`docs/handoffs/HANDOFF_2026-12-27_janela_choke.md`; as 2 leituras confirmadas; a versão 1.0.0 inteira publicada pelo dono, GitHub `def0ea2`, com a suíte do Windows em 3547 passed + 12 skipped);
por cima, só documentos: a página do projeto para o público (D-2026-12-27-2), com o `README.md` refeito, o `ROADMAP.md`, os artigos e os agradecimentos em `REFERENCES.md`, o `CONTRIBUTING.md` e o `CITATION.cff` (`docs/handoffs/HANDOFF_2026-12-27_pagina_publica.md`); o repositório é público, e por cima, as equações do manual técnico na página do GitHub (D-2026-12-27-4, BUGS.md §56),
em que as numeradas saíam empilhadas e as últimas não se desenhavam: a escrita que o GitHub desenha certo (`scripts/manual_equacoes.py`) e o Markdown em dois arquivos por língua, com o Word e o PDF num manual só (`docs/handoffs/HANDOFF_2026-12-27_equacoes_github.md`; publicadas, GitHub `dcc1a18`). A etiqueta `v1.0.0` fica em `def0ea2`, o commit de que o instalador
foi montado; por cima, a versão 1.0.1 (D-2026-12-27-5, BUGS.md §57), sem mudar número nenhum: o programa instalado fechava ao abrir, calado, num Windows com um driver de vídeo antigo; os executáveis saem sem o Control Flow Guard (`instalador/sem_cfg.py`), e a placa testa-se num processo à parte antes de o programa a usar
(`gui/vista3d/escolha_gl.py`, `prova_gl.py`), com o processador, ou ninguém, a desenhar a vista 3D quando ela não serve; os manuais na edição 17 (pt) e 16 (en); fica aberto o débito `ERRO-SEM-AVISO` (`docs/handoffs/HANDOFF_2026-12-27_abrir_sem_a_placa.md`, o mais recente). A F8 fica para outra revisão: «o F8 vamos em uma nova revisão daqui a um tempo».

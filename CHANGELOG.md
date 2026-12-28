# CHANGELOG

> O registro público: uma linha por frente que entrou, no commit de docs que acompanha o código. A narrativa e os
> números ficam nas sessões (`docs/sessions/`).

## 2026-12-27 — versão 1.0.1
- O programa instalado abre também num computador em que o driver da placa de vídeo tem defeito (D-2026-12-27-5, BUGS.md §57). A versão 1.0.0 podia fechar ao abrir, sem mensagem nenhuma: aconteceu num Windows 10 com um driver da Intel de 2017.
- No Windows, o programa testa a placa de vídeo à parte antes de a usar, na primeira vez e quando a placa, o driver ou a versão do programa mudam. Se ela não passar, a vista 3D é desenhada pelo processador, ou fica desligada, e o painel **Messages** diz porquê.
- Os executáveis do pacote saem sem o Control Flow Guard, a proteção do Windows que fechava o programa, como o Python oficial.
- Os manuais: o português na edição 17 e o inglês na edição 16.
  Nenhum número muda, e nada do que já se calculou pede outro cálculo (MODEL_VERSION 2).

## 2026-12-27 — a página do projeto
- O `README.md` para quem chega, com imagens e a árvore inteira do repositório; o que vem na próxima revisão, em `ROADMAP.md`; e como participar, em `CONTRIBUTING.md` (D-2026-12-27-2).
- Os artigos, os livros e os relatórios que o programa usa, com o DOI e o uso de cada um, e os agradecimentos, em `REFERENCES.md`. Cada referência foi conferida na fonte. Como citar o programa: `CITATION.cff`.
- Um formulário para contar um erro, em inglês, português e espanhol. O que se confirma é corrigido numa revisão futura, e só o autor altera o repositório (D-2026-12-27-3).
- A pasta `arquivos/` já não tem nada no repositório.
- As equações do manual técnico desenham-se certas na página do GitHub, em português e em inglês (D-2026-12-27-4, BUGS.md §56). Antes as numeradas saíam empilhadas na vertical, e as últimas não apareciam. O Markdown dele está agora em dois arquivos; o Word e o PDF continuam um manual só, com as mesmas equações.
  Só documentos: o programa é o da versão 1.0.0.

## 2026-12-26 — versão 1.0.0, o primeiro lançamento público
- Os acabamentos da primeira versão pública (D-2026-12-26-2, BUGS.md §53): um conjunto só de ícones na barra, nos menus, na árvore e no Messages, no tema claro e no escuro; a janela **About** com a versão, a licença e os avisos de terceiros; e **File → Open example project**, que abre o projeto dos manuais.
- Os desenhos: os números e as cotas já não saem por cima das linhas nem uns dos outros, em 2D, em 3D e nos arquivos exportados, e num SVG os textos têm o tamanho da tela. Os botões por cima do desenho têm todos o mesmo tamanho.
- O Properties já não corta linhas ao meio.
- Um projeto simulado num computador abre noutro com os resultados válidos, também do Windows para o Linux e ao contrário. Antes o programa dizia que eram de outras entradas.
  Nenhum número muda, e nada do que já se calculou pede outro cálculo (MODEL_VERSION 2).
- A seção da carcaça exata que se lê (D-2026-12-26-1, BUGS.md §52): o metal da tira aparece em cinzento, também no corte pelo eixo, a parede é a linha exata, e não a dos lados da malha, e as cores suaves já não saem serrilhadas junto da parede. Nos desenhos de um choke, em que o plano também corta as células,
  a cor é a do lugar em que ele passa. Os números são os de antes (MODEL_VERSION 2).
- O choke no CFD (BUGS.md §52): no projeto de exemplo, com um passo de tempo grande e células finas atravessadas pelo jato de uma janela, a simulação dava em alguns instantes um jato de 300 m/s que nenhum fluido faz, e a erosão dele não valia. A malha do obturador mudou, o aviso do número de Courant acima de 20 sai com
  qualquer fluido, e o programa confere agora, em qualquer simulação, que o fluido não ganha energia em lugar nenhum. **Um choke já simulado tem de ser simulado de novo.** O do exemplo foi, e os números dele nos manuais são os novos. As fórmulas da norma e os outros cortes não mudam.
- Num choke, um aviso quando a janela em que a areia anda é menor que 300 D/U (D-2026-12-27-1, BUGS.md §55): o escoamento muda devagar, e no do projeto de exemplo o pico da erosão de uma janela de 100 D/U chegou a quase uma vez e meia o de outra. Nenhum número muda.
- Os manuais: o português na edição 16 e o inglês na edição 15.
- O instalador do Windows (D-2026-12-26-4, BUGS.md §54): um arquivo só, em português, inglês e espanhol, que instala o Erosion Rate sem pedir administrador, com a parte do OpenFOAM® v2606 que ele usa, se você quiser. O Microsoft MPI, que o solver pede, é baixado do site da Microsoft
  quando falta. O desinstalador deixa os projetos e as simulações onde estão.
- A licença: GNU General Public License, versão 3 ou posterior. O software de outros que vai no pacote, com a licença e o código-fonte de cada um, está em `THIRD_PARTY_NOTICES.txt`.
- O programa instalado usa primeiro o solver que veio com ele; o do computador escolhe-se em **Tools → CFD environment…**.
  Nenhum número muda, e nada do que já se calculou pede outro cálculo (MODEL_VERSION 2).

## 2026-12-25
- As camadas do duto flexível, cada uma com as medidas dela (D-2026-12-25-5, BUGS.md §51): na análise do riser, o botão **Layer data…** da tabela das camadas pede os fios, os perfis, as fitas ou a tira da carcaça, com o ângulo, o sentido e o número deles. O programa calcula o enchimento, a folga e o
  passo, avisa quando as camadas não batem umas com as outras, e desenha tudo na seção e numa vista 3D do duto descascado. Nenhuma medida tem valor sugerido.
- A carcaça exata no CFD (D-2026-12-25-6), numa página nova da janela «CFD setup», desligada no começo: a tira intertravada entra na malha com a forma dela, em hélice, também numa curva, com o passo do usuário ao longo do duto. O programa recusa uma folga que o intertravamento não deixa. Saem a perda de
  pressão da carcaça, a parte da tira em que a areia bate mais e o fator de geometria que o CFD dá, para comparar com o do modelo empírico.
- O parar da simulação que não se perde (BUGS.md §51): um **Stop** pedido enquanto o solver ainda se carregava só valia mais de um minuto depois.
- A pressão absoluta dada depois de simular (BUGS.md §51): a mudança de densidade que ela causaria, e o aviso, saem agora da pressão que está na janela, sem simular outra vez. Antes ficavam os da simulação.
- Um desenho 2D ajusta-se à janela contando com os textos no tamanho em que eles se leem: antes, um texto comprido podia sair cortado na borda.
  Nenhum número que já existia muda, e nada do que já se calculou pede outro cálculo (MODEL_VERSION 2).
- Os manuais: o português na edição 15 e o inglês na edição 14.
- A vista 3D com o mouse dos programas de engenharia (D-2026-12-25-1, BUGS.md §50): o botão do meio gira em volta do ponto debaixo do cursor, Ctrl e Shift movem e aproximam, nos dois costumes que há, o direito marca a região a aproximar, e a roda aproxima no cursor. O giro é completo em qualquer
  direção; antes a vista parava a 90° e nunca passava por cima da peça. Há sete vistas padrão nos botões, no menu, no teclado numérico e nos eixos do canto, a vista anterior e a seguinte, e a projeção ortográfica.
- Os campos do CFD em valores suaves (D-2026-12-25-2): a cor passa de uma célula à outra sem degrau, com uma paleta do azul ao vermelho. O botão **Colours** volta a uma cor por célula e escolhe a paleta, o número de cores, as linhas da malha, a escala logarítmica e a faixa de cada desenho. Os números são os de antes.
- As equações do usuário (D-2026-12-25-3): em **Tools → CFD equations…** escreve-se uma conta com as variáveis da simulação (a velocidade, a pressão, a tensão na parede, a erosão, a geometria, o tempo, a iteração, os resíduos, os dados do caso). O programa confere as unidades enquanto se escreve, e mostra
  o resultado em cores na aba Model, em curva na Charts ou como um número na Results e no relatório. Há 15 exemplos prontos.
- A parede que recua com a erosão (D-2026-12-25-4), numa página nova da janela «CFD setup», desligada no começo: em cada etapa a parede perde o que o mapa diz, a malha acompanha-a, e o escoamento e a areia calculam-se de novo na forma gasta, até ao prazo pedido, até ao furo ou até onde a malha aguenta. Saem a
  profundidade no tempo e ao longo do tubo, a cova em dois cortes, a parede gasta em 3D e a vida com e sem o recuo.
  Nenhum número que já existia muda, e nada do que já se calculou pede outro cálculo (MODEL_VERSION 2).
- Os manuais: o português na edição 14 e o inglês na edição 13.

## 2026-12-24
- A sonda e o choke no CFD (D-2026-12-24-4, BUGS.md §49): um corte com uma sonda intrusiva ganha malha, com o diâmetro da haste, quanto ela entra e de que lado pedidos na página Hot spot, e o programa dá a perda média na face da ponta, que é o que uma sonda mede. A galeria de um
  choke passa a ser base de uma análise de CFD, com uma página Choke em que se dão as medidas do fabricante: a gaiola, as janelas, o obturador, o furo e a saída. Ali o escoamento é sempre no tempo, e a erosão sai por parte. O programa não sugere medida nenhuma, e diz a que falta.
  Um corte sem sonda e sem choke dá os mesmos números de antes, e nada do que já se calculou pede outro cálculo (MODEL_VERSION 2).
- A vista 3D de cada componente de uma análise de erosão, na aba Model, com as medidas do desenho cotado e a parede exposta à areia em vermelho.
- Três avisos novos na simulação no tempo: num gás que se expande, o passo de tempo grande demais (o número de Courant acima de 20) e a pressão que o solver cortou para continuar; em qualquer fluido, uma janela da areia mais curta do que ele leva para atravessar o corte.
- No riser por catenária, um espaçamento dos pontos pequeno demais é recusado na hora (BUGS.md §49): antes a recusa vinha só depois de encher a memória, e um valor minúsculo prendia o programa. Os pontos de um espaçamento aceito são os mesmos.
- Os manuais: o português na edição 13 e o inglês na edição 12.
- O parar no Windows (BUGS.md §48): um processo do solver podia continuar depois de o usuário parar a simulação, quando o programa estava ocupado no instante de o abrir. O processo só anda agora depois de estar no grupo que o encerra, e o parar só volta quando
  cada um acabou. Achado pelo portão do push. Nenhum número e nenhuma tela mudam.
- O fluido que se comprime no CFD (D-2026-12-24-3, BUGS.md §47): na página Flow, a densidade da mistura pode mudar com a pressão e a temperatura, com a energia do fluido na conta, no permanente e no tempo, e a areia sente a densidade
  de cada lugar. O programa diz antes de simular quando a vazão não passa num lugar mais depressa do que o som, e quando falta pouco. Na redução do projeto de exemplo a densidade muda 10.8 %: a queda de pressão sobe 6.8 %, e o pico da erosão fica dentro do acaso dos grãos. Desligado, que é como uma análise começa, nenhum número muda, e nada do que já se
  calculou pede outro cálculo (MODEL_VERSION 2).
- Os manuais: o português na edição 12 e o inglês na edição 11.
- O escoamento que muda no tempo no CFD (D-2026-12-24-2, BUGS.md §46): a janela «CFD setup» ganha a página In time. Onde a simulação permanente não assenta, o programa continua dela no tempo, com o solver instalado, até as
  médias da queda de pressão e da tensão no alvo se saberem com o erro pedido, e a areia anda no escoamento que muda, de instante em instante. Na tela: o gráfico dos dois monitores, a velocidade em
  cada instante, a média e quanto ela oscila; e o erro do pico que vem do pedaço simulado. Medido num tê de perna cega curta: o permanente, que ali não assenta, dava um pico de erosão quase quatro vezes maior que o do
  escoamento que muda. O projeto de exemplo ganha uma análise para isso. Desligado, que é como uma análise começa, nenhum número
  muda, e nada do que já se calculou pede outro cálculo (MODEL_VERSION 2).
- Os manuais: o português na edição 11 e o inglês na edição 10.
- O ricochete da areia no CFD (D-2026-12-24-1, BUGS.md §45): a aba Sand ganha três modelos, com o de Grant e Tabakoff no começo, medido com areia de quartzo e com o acaso de cada
  choque; o de Forder e outros; e as duas restituições constantes, as de antes. Ganha também a aspereza da parede. As trajetórias são agora calculadas pelo próprio programa, em vários processos, no
  escoamento já simulado: o solver faz só a malha e o escoamento. Nada se ajusta aos ensaios. Nos 14 ensaios medidos a conta vai de 0.20 a 2.08 vezes o medido, contra 0.05 a 4.13 da versão anterior, com 7 dentro do fator 2;
  onde dá menos, a causa mais provável é a
  equação da erosão, que não tem a forma do grão (manual técnico, 26.10). A erosão do CFD calculada antes aparece como de outras entradas: peça outro cálculo; a
  malha e o escoamento valem como estão. Nenhum número das fórmulas da norma mudou (MODEL_VERSION 2).
- Três correções da erosão por impacto da versão anterior (BUGS.md §45): o espalhamento dos grãos pela turbulência, que saía com um terço da força devida e juntava a areia fina perto da parede; o choque, agora o da superfície do grão na
  parede lisa, e não o do centro dele na face plana da malha; e o aviso da areia no fundo do tubo, que não contava os grãos que escorregam.
- Os manuais: o português na edição 10 e o inglês na edição 9.

## 2026-12-23
- A areia e a erosão por impacto no CFD (D-2026-12-23-2, BUGS.md §43): a janela «CFD setup» ganha as abas Sand e Erosion. O programa lança
  as partículas no escoamento calculado, em rodadas, até o pico da erosão deixar de depender do acaso, guarda cada choque na parede e calcula a perda
  com as equações da referência de cálculo. O resultado: o mapa e as trajetórias em 3D, até cinco pontos de maior erosão com a razão para o modelo empírico da
  análise de base, três gráficos, o estudo de malha automático com a incerteza dela, e um relatório em PDF ou HTML. As duas restituições são
  entradas, e nenhum número se ajusta aos ensaios. Com areia em gás a baixa pressão, o pico pode sair várias vezes o de um ensaio, por causa do
  ricochete de parede lisa: a tela e o relatório avisam (débito `CFD-RICOCHETE`). Nenhum número que já existia mudou (MODEL_VERSION 2).
- A curva com gás leve e devagar ganha um aviso (D-2026-12-23-3, BUGS.md §44): a correção do tamanho do grão da norma divide a erosão por
  dezenas mesmo com grãos que o gás não desvia, e ensaios publicados com ar a 11, 15 e 19 m/s mediram de 13 a 65 vezes a fórmula. O aviso diz por
  quanto ela dividiu; o número continua o da norma (MODEL_VERSION 2).
- A simulação do escoamento num corte muito comprido parte de um escoamento certo (BUGS.md §43): antes, num de 84 diâmetros, o de partida não se
  resolvia, e isso levava minutos.
- A erosão por impacto avisa quando a areia chega ao alvo pelo fundo de um tubo deitado: o ricochete liso não a levanta, e a conta pode dar várias
  vezes menos que um ensaio (D-2026-12-23-2, leitura 21; BUGS.md §43).
- A malha de uma redução aperta-se ao longo do tubo junto das duas bocas do cone, até a altura da primeira célula (D-2026-12-23-2, leitura 20; BUGS.md
  §43): o maior desgaste pode ficar ali, e a malha de antes o media por baixo. As malhas com uma redução se geram de novo, com mais células: 13 % no exemplo
  dos manuais, de 40 a 50 % num corte curto.
- Parar uma simulação no Windows só volta depois de o último processo do solver acabar (BUGS.md §43).
- A barra de estado diz o passo do solver enquanto ele não dá a primeira iteração; antes ela ficava vazia (BUGS.md §43).
- Os manuais: o português na edição 9 e o inglês na edição 8, com a areia, a erosão e a comparação com os ensaios medidos.
- O corte da geometria do CFD deixa 2 D de tubo reto entre o plano que a entrada copia e o primeiro componente (D-2026-12-23-1, leitura
  15; BUGS.md §42). O trecho a montante mínimo passa de 5 D a 7 D: sem essa folga, o escoamento que chegava ao alvo não era o de um tubo
  longo. Uma malha gerada com o trecho mínimo aparece agora como de outras entradas: gere-a de novo.
- A altura da primeira célula da malha sai do y⁺ pedido no tubo mais largo do corte, e não mais no lugar mais estreito do alvo
  (D-2026-12-23-1, leitura 16; BUGS.md §42): numa redução, a célula ficava pequena demais para a lei de parede no tubo de antes dela. A
  tela mostra o y⁺ dos dois lugares. As malhas de redução e de cordão de solda se geram de novo.
- O escoamento do CFD (D-2026-12-23-1, BUGS.md §42): a janela «CFD setup» ganha as abas Flow e Simulate. O programa simula na malha da
  análise o escoamento permanente do fluido dela (k-ω SST ou laminar), com a entrada reciclada, em segundo plano, com o solver de CFD
  instalado no computador e sem terminal. O andamento aparece na janela, na barra de estado e nos gráficos; a simulação se para, se
  continua e se recomeça; e o programa mede com quantos processos o computador anda mais depressa. A conta só converge com os resíduos
  E os monitores; uma que diverge para sozinha, e uma que não assenta sai com o aviso. O resultado vem conferido (o atrito contra o de um
  tubo longo, o y⁺, a densidade e o refluxo, com a saída que se alonga) em seis desenhos e três gráficos. A areia e a erosão por CFD são
  da etapa seguinte. Nenhum número que já existia mudou (MODEL_VERSION 2).
- O desenho 2D exportado em PNG sai com os textos no tamanho que eles têm na tela, como no SVG: antes, com metade dele (BUGS.md §42).

## 2026-12-22
- A malha do CFD (D-2026-12-22-4, BUGS.md §41): a janela «CFD setup» ganha as abas Mesh e Generate. O programa calcula cada ponto de
  uma malha estruturada do corte (tubo reto, curva, redução, solda, tê cego, duto flexível e riser), com a parede na superfície
  exata, e mostra os números e três desenhos dela antes de gerar. **Generate mesh** a grava no disco em segundo plano, com o solver de
  CFD instalado no computador, sem terminal, e só a aceita depois de conferida. A janela nova **Tools → CFD environment…** acha a
  instalação, testa-a e escolhe a pasta dos casos. Quem não a usa não precisa de solver nenhum. Entra a dependência `numpy`, que o
  `matplotlib` já trazia. Nenhum número que já existia mudou (MODEL_VERSION 2).
- A análise «CFD setup» pede o comprimento da perna cega do tê e as medidas do cordão da solda, e o alvo de uma solda passa a ser o
  cordão com um trecho de tubo.
- No Properties, um nome de linha comprido quebra a linha em vez de empurrar os valores para fora do painel.
- Os manuais: o português na edição 7 e o inglês na edição 6, com a malha do CFD.
- A fase CFD começa pela preparação da geometria (D-2026-12-22-3, BUGS.md §40): uma análise nova no menu Tools, «CFD setup», com
  base numa rota, num riser ou num componente. Ela lista os pontos quentes em ordem de perda, monta a linha de centro exata,
  calcula o tubo de antes e de depois do ponto escolhido, com a origem de cada comprimento, e corta a geometria sem partir
  nenhum componente. A aba Model mostra os pontos sobre a linha, o corte em escala e o corte em 3D; um clique num número o
  escolhe. Ela ainda não simula nada e não usa outro programa. Nenhum número que já existia mudou (MODEL_VERSION 2).
- Na aba Model, a legenda com cores (a da rota e a do riser) não corta mais o fim do nome mais longo (BUGS.md §40).
- Os manuais: o português na edição 6 e o inglês na edição 5, com a preparação do CFD.
- A segunda verificação das leituras (D-2026-12-22-2, BUGS.md §39). No tubo reto e no lado a jusante da solda, o aviso de um
  material dúctil que não é aço diz também para que lado o número erra (um PRFV ou um PEAD perde mais que o aço); com um
  material frágil ou do usuário, diz que o lado não se sabe. As curvas contra a velocidade da gestão de areia e da sonda dizem
  quantos pontos estão fora de uma faixa. A F(α) de 2007 passa a ser a causa mais provável da Tabela E-4, e não a provada.
  Nenhum número calculado mudou (MODEL_VERSION 2).
- A verificação das leituras do material do usuário e da edição de 2007 (D-2026-12-22-1, BUGS.md §38). O tubo reto e o lado a
  jusante da solda avisam quando o material não é aço ou o agente não erode como o quartzo: a equação deles é de um tubo de
  aço com quartzo, e o número não muda. O cavaco metálico é recusado sobre um material da biblioteca que não é aço. O aviso
  do ângulo do K vale também num material frágil. A densidade da partícula é conferida em todo componente, e a sensibilidade
  diz quantos pontos estão fora de uma faixa. Nenhum número calculado mudou (MODEL_VERSION 2).
- A causa dos desvios do Apêndice E dita por tabela: a E-4 sai da F(α) de 2007 (o caso 10 fica sem causa determinada), a E-5
  aponta para a densidade daquela edição, e a E-3 está no arredondamento.
- Os manuais: o português na edição 5 e o inglês na edição 4.

## 2026-12-21
- O material do usuário na análise de erosão (D-2026-12-21-7, BUGS.md §36): a densidade, a curva F(α), o K e o n de um
  material que a biblioteca não tem, digitados ou vindos de uma análise de ensaio do projeto. O número que falta é
  recusado com o nome dele, e avisos cobrem o ângulo do ensaio, as velocidades ensaiadas e o modelo só de aço. Os números
  que já existiam não mudaram (MODEL_VERSION 2).
- A causa dos desvios contra o Apêndice E da norma (D-2026-12-21-8, BUGS.md §37): as tabelas saem da edição de novembro de
  2007, e uma régua nova o prova, com os 72 resultados que aquela edição imprime do programa dela. O programa segue a
  edição de hoje, e nenhuma conta mudou.
- Os manuais: o português na edição 4 e o inglês na edição 3, com o material do usuário e a causa dos desvios.
- As decisões das quatro análises conferidas de novo (D-2026-12-21-6, BUGS.md §35): 21 das 27 leituras se sustentam, e 6
  ganham um aviso, uma nota na janela ou o nome certo. A sonda avisa quando a base usa F(α) = 1, que ali dá menos areia; a
  gestão compara a sobre-espessura da carcaça do flexível com a erosão tolerável dela; o ensaio diz o que a perda a 90°
  faz com o K de um material dúctil. Nenhum número calculado mudou (MODEL_VERSION 2).
- Quatro análises novas no menu Tools (D-2026-12-21-2 a -4), cada uma com janela, Properties, Results e, nas três
  primeiras, gráfico: a vazão de areia que explica a perda medida pela sonda; o K e o n de um material pelo ensaio
  dele; a gestão de areia (a areia que a linha aceita por ano, a classe de serviço erosivo e as salvaguardas); e o
  diagnóstico de falha de choke (dos sintomas às causas). Nenhum número que já existia mudou (MODEL_VERSION 2).
- As caixas numéricas guardam o número digitado inteiro (D-2026-12-21-1, BUGS.md §29): o expoente vale, a vírgula só
  num sistema de vírgula decimal, e o que não é um número da faixa fica em vermelho com o motivo, em vez de voltar em
  silêncio ao valor de antes. A roda do mouse só muda a caixa com o foco. O OK não fecha a janela, nem perde uma tabela,
  com uma entrada recusada.
- Uma análise de erosão que o programa não lê diz o motivo nas abas Model e Charts (BUGS.md §30); a janela do riser não
  troca mais em silêncio uma base que deixou de servir (BUGS.md §33).
- As réguas conferem a imagem da vista 3D pelos pixels (BUGS.md §31) e, no Windows, medem os textos com a fonte das
  janelas (BUGS.md §32).
- Os manuais: o português na edição 3 e o inglês na edição 2, com as quatro análises (as Seções 16 a 19 do manual do
  usuário), as figuras 26 a 33 e o projeto de exemplo com uma análise de cada tipo.

## 2026-12-20
- Os manuais em inglês (D-2026-12-20-3): `docs/manual/en/MANUAL_USUARIO` e `MANUAL_TECNICO` em Markdown, Word e PDF,
  na mesma organização ISO dos de português, com as figuras e as capturas da tela em inglês; a régua confere que o
  inglês acompanha o português (as mesmas seções, figuras, tabelas e fórmulas nos mesmos números). O menu Help
  ganha User manual e Technical manual, que abrem o PDF na língua da tela (o espanhol abre o inglês). Nenhum número
  mudou (MODEL_VERSION 2).
- O desenho exportado em SVG pela aba Model (BUGS.md §27): a espessura de cada linha escrita na escala do desenho;
  antes o Word e o PDF dos manuais (e todo leitor que ignora o `non-scaling-stroke`) sumiam com as linhas do perfil
  do riser, do isométrico e do choke e engrossavam as dos componentes. Nenhum número mudou (MODEL_VERSION 2).
- Os manuais em português na organização das Diretivas ISO/IEC, Parte 2 (D-2026-12-20-2): edição 2, com Sumário,
  Prefácio, Introdução, Escopo, Referências normativas, Termos, anexos e Bibliografia; cada figura, tabela e fórmula
  numerada e citada no texto (a fórmula também com o número da norma); o cabeçalho de página com o título e a edição
  no Word e no PDF; as capturas da choke depois do Calcular e a da rota em vista geral e dois detalhes; os dois
  diagramas do manual técnico como mapas mentais. A régua confere a organização e cada remissão.
- A régua do desenho exportado em PDF no Windows (BUGS.md §26): o processo das réguas lá não tem fonte nenhuma, e o
  PDF dele saía sem texto; a régua passa a exportar o mesmo desenho na plataforma nativa num processo à parte e a
  medi-lo. O programa não muda (o PDF exportado no Windows sempre teve o texto). As leituras das D-2026-12-19-10 e
  -11 confirmadas pelo dono; a organização dos manuais num padrão normativo (D-2026-12-20-1) vem na etapa 2.

## 2026-12-19
- Os manuais em Word e em PDF (D-2026-12-19-11): `docs/manual/pt/MANUAL_USUARIO.docx`/`.pdf` e
  `MANUAL_TECNICO.docx`/`.pdf`, gerados do Markdown por `scripts/manual_word.py`; no Word cada equação é uma equação
  nativa (editável no editor de equações) e as figuras vão dentro do arquivo; o PDF pelo XeLaTeX, do mesmo texto. A
  régua confere que os dois são os do Markdown atual.
- Os manuais em português (D-2026-12-19-10): o manual do usuário (`docs/manual/pt/MANUAL_USUARIO.md`, 14 capítulos e
  o apêndice de todos os avisos e erros, com o projeto de exemplo `docs/manual/exemplos/projeto_exemplo.json` passo
  a passo) e o manual técnico (`docs/manual/pt/MANUAL_TECNICO.md`, cada equação em LaTeX, cada método, a matriz
  equação → função → régua; a norma só citada, sem as constantes das tabelas); os desenhos e os gráficos em SVG e as
  capturas em PNG saem do programa (`scripts/manual_figuras.py`); a régua `tests/unit/test_manuais.py`. O inglês e o
  menu Help vêm na etapa 2.
- O desenho exportado pela aba Model (BUGS.md §25): o SVG e o PDF saem com os textos das cotas legíveis (antes, o
  SVG da rota, do riser e do choke e todo PDF saíam sem texto), e nenhum texto fica cortado na borda (o rótulo das
  janelas da gaiola do choke, também no PNG). Nenhum número mudou (MODEL_VERSION 2).
- A fase 4 da janela principal, o riser flexível (D-2026-12-19-1): um tipo novo de análise (Tools → New flexible
  riser analysis…) com base numa análise de erosão do duto flexível; o perfil por pontos x, y, z (digitados ou de um
  CSV, o raio pelos três pontos) ou pela catenária estática (h, θ, Δs); o raio da conta é o MBR de projeto da base e
  só passa ao raio local de cada ponto quando a caixa é marcada, com os avisos; a aba Model desenha o perfil (as
  cotas h e X, o TDP e o menor raio, cada trecho na cor da perda) e a seção com as camadas digitadas; a aba Charts
  mostra o raio e a perda ao longo do riser; o Properties e a aba Results trazem o ponto que governa. A leitura dos
  nós da rota que não se arrastam foi confirmada pelo dono. Nenhum número de erosão mudou (MODEL_VERSION 2).
- Os gráficos de caso no riser (D-2026-12-19-2): com um riser calculado selecionado, a sensibilidade, a vida e o
  F(α) da aba Charts usam o caso que governa (o da base com o MBR de projeto, ou o do ponto que governa com o raio
  local), dito na primeira linha do texto; um riser sem conta pede o riser calculado. As cinco leituras da fase 4
  foram confirmadas pelo dono. Nenhum número de erosão mudou (MODEL_VERSION 2).
- A caixa Chart lista só os gráficos que funcionam com a análise selecionada (D-2026-12-19-3): com o riser não
  aparece mais a rota em branco, com uma análise de erosão não aparecem os do riser e o da rota, com uma rota só as
  barras e a validação. As duas leituras dos gráficos do riser foram confirmadas pelo dono.
- As casas decimais da tela (D-2026-12-19-4): View → Decimal places, de 0 a 10 (3 por padrão) ou todos os dígitos;
  as tabelas, o Properties, o Messages, a legenda e as cotas saem com as casas escolhidas, abaixo da última casa em
  notação científica; o valor exato fica na dica, no Copy e no Export do Messages; as contas e o arquivo guardam o
  número inteiro. As três leituras da caixa Chart por seleção foram confirmadas pelo dono.
- A fase 5 da janela principal, a vista 3D (D-2026-12-19-5): na aba Model, a rota e o riser em 3D (a caixa ao lado
  do título), em escala verdadeira, cada peça na cor da perda, as curvas com o raio R·D tangentes aos tubos, girar,
  mover e aproximar com o mouse, Fit view e PNG. As dependências novas: pyqtgraph e PyOpenGL. Nenhum número de
  erosão mudou (MODEL_VERSION 2). O roteiro do dono voltou todo OK, com as 14 leituras das casas decimais e da
  vista 3D confirmadas; a régua da altura da aba Model passou a conferir a dica de tamanho (BUGS.md §19).
- A seção do riser pela especificação de dutos flexíveis não aderidos (D-2026-12-19-6): os 11 tipos de camada com os
  nomes dela, a família do produto (II ou III, as de furo rugoso), o botão **Fill typical layers** que põe a pilha
  típica da família na tabela vazia (as espessuras são do usuário) e a conferência da pilha, que dá avisos (o tipo
  que falta, a armadura de pressão na família II, as armaduras de tração em número ímpar, a ordem das camadas). A
  coluna da unidade da legenda da seção volta a esticar ao abrir um riser novo. Nenhum número de erosão mudou
  (MODEL_VERSION 2).
- Os parâmetros da aba Charts gravados com cada análise (D-2026-12-19-7): a entrada variada, a saída, a faixa, os
  pontos, a espessura admissível e o horizonte voltam ao selecionar a análise, depois de recalcular e ao abrir o
  projeto; uma análise nova abre com os valores iniciais, e não mais com os da análise vista antes.
- O zoom e o arraste do desenho 2D da aba Model ficam quando a janela ou os painéis mudam de tamanho
  (D-2026-12-19-8), como na vista 3D; até o primeiro gesto, o desenho continua se reajustando.
- O desenho 2D da aba Model não empurra mais a legenda e as notas para fora da vista depois da vista 3D (o print do
  dono do perfil do riser; BUGS.md §23).
- A abertura mínima de choke nas abas Model e Charts (D-2026-12-19-9, BUGS.md §24): antes, com ela selecionada, as
  duas abas diziam «No erosion analysis selected». Agora a Model mostra o corte esquemático e a vista 3D de um choke
  de gaiola (sem escala, com P1 e P2 e a legenda das grandezas) e a Charts os gráficos «abertura mínima × V_c» (os
  degraus da tabela para a carga do caso e o ponto de operação) e «V_c × queda de pressão»; uma análise de um tipo
  sem desenho nem gráfico diz qual é. Nenhum número mudou (MODEL_VERSION 2).

## 2026-12-18
- A persistência completa: a gravação atômica e a leitura estrita do projeto, a pergunta antes de descartar
  alterações não salvas (o * no título), o Save As com a extensão, os ícones das ações e o do programa; a janela de
  erosão nasce grande; o nome da norma sai da tela e o README traz a referência e o aviso de independência.
- A fase 1 da janela principal: a aba Model com o desenho cotado dos 9 componentes; a aba Charts com a
  sensibilidade a uma entrada, a perda acumulada e a vida, e a função F(α); exportação em PNG, SVG e PDF; nas três
  línguas. O resultado de outro caso não fica mais na aba Results ao abrir um projeto ou guardar outro caso.
  Nenhum número de erosão mudou (MODEL_VERSION 2).
- A fase 2 da janela principal: a janela da abertura mínima de choke (Tools → Minimum choke opening…), com a carga
  em g/s, kg/s ou ton/ano e a tabela de orientação com a célula usada; o gráfico dos ensaios de validação na aba
  Charts (o programa e o cálculo impresso contra o medido, com o fator 2); os valores medidos dos ensaios entram no
  acervo (D-2026-12-18-3). Nenhum número de erosão mudou (MODEL_VERSION 2).
- Os ajustes do roteiro da fase 2: as caixas de escolha não cortam mais o texto, em nenhuma janela nem língua; a
  janela de erosão não nasce esticada quando o sistema entrega dois monitores como uma tela só (D-2026-12-18-4).
- A caixa «Input varied» da aba Charts acompanha a lista de entradas do caso também no Windows (ela aparecia vazia
  e ficava estreita depois de preenchida).
- As análises do projeto (D-2026-12-18-5): cada cálculo de erosão ou de abertura de choke é uma análise guardada no
  projeto, com nome e estado na árvore, em cadeia; o menu Edit edita, recalcula, duplica, renomeia e apaga; o
  Properties resume a análise selecionada; o Messages junta o registro, os avisos e os erros, com filtro, cópia e
  exportação; as entradas da abertura de choke ficam no projeto; os números dos avisos aparecem inteiros. O arquivo
  passa ao formato 2 (o 1 abre e migra). Nenhum número de erosão mudou (MODEL_VERSION 2).
- Os ajustes do print da estrutura: as colunas da hora, da gravidade e da origem do Messages, a legenda da aba Model,
  a aba Results e a tabela da janela de erosão não cortam mais o texto; as colunas do Messages se ajustam ao texto e
  podem ser arrastadas (o duplo clique na divisa volta ao texto); as linhas antigas do Messages trocam de língua junto
  com a tela.
- A rota (Tools → New route analysis…): a linha de produção ou a anular nó a nó, com a importação de CSV, sobre uma
  análise de erosão base; a perda anual de cada componente (o tubo reto de cada trecho e o componente de cada nó)
  pelo mesmo cálculo da janela de erosão; na aba Model o isométrico com as cotas de comprimento verdadeiro e cada
  componente na cor da sua perda; na Results uma linha por componente; na Charts as barras por componente. O
  Properties não corta mais um valor longo. Nenhum número de erosão mudou (MODEL_VERSION 2).
- O desenho da rota (D-2026-12-18-7): a entrada e a saída marcadas no isométrico, com uma seta no começo e outra no
  fim; o botão **Reverse flow** na janela da rota; o número dos nós, o nome dos eixos e o texto das cotas
  arrastam-se com o mouse, presos ao seu ponto por uma linha tracejada, e a linha de cota anda só na perpendicular
  ao tubo; o arranjo vai com o projeto, fora das entradas (não muda cálculo), e **Reset layout** volta ao
  automático; arrastar o fundo move a vista. Nenhum número de erosão mudou (MODEL_VERSION 2).

## 2026-12-17
- A fundação: a árvore em camadas, os documentos de memória, o vigia, o push gate, a catraca, o censo, o alcance
  das réguas, a varredura de integridade, a janela principal e a peça das janelas acessíveis, com as réguas pela tela.
- A 1.ª frente: os modelos da DNV-RP-O501 (tubo reto, solda, curva, tê cego, redução, sonda, flexível, galeria de
  choke; black oil; abertura de choke; ajuste de ensaio), a tela em português, inglês e espanhol e a janela de
  cálculo de erosão; validados contra o exemplo da norma e o Apêndice E. MODEL_VERSION 2.

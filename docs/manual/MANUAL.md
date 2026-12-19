# Erosion Rate — o manual do usuário

> O manual descreve o que a TELA mostra, com os nomes da tela. Cada frente que muda a tela atualiza a secção
> dela no mesmo commit de documentação. Métodos citam-se pela literatura original (o autor e o ano).

## 1. A janela principal

- **Menus**: File (New, Open, Save, Save As, Exit) · Edit (as ações sobre a análise selecionada — abaixo) · View
  (mostra e esconde os painéis) · Tools (**New erosion analysis…**, **New minimum choke opening analysis…**) ·
  Help (About). A barra de ferramentas repete New, Open, Save e Save As, com ícones (passe o mouse para ver o nome).
  O título da janela mostra o nome do projeto; um **\*** depois do nome quer dizer que há alterações não salvas.
- **Painel Project** (à esquerda): o projeto e as suas **análises**, uma por linha, com o nome e o estado. Cada
  cálculo que você faz vira uma análise guardada no projeto; uma análise que depende de outra aparece debaixo dela.
  O nome automático é o tipo e a ordem (ex.: «Erosion 1 — Pipe bend»); **Rename…** dá outro. Os estados:
  **Not calculated** (nunca calculada nesta sessão — abrir um projeto não recalcula), **Calculated**, **Out of
  date** (as entradas, ou uma análise de cima, mudaram depois do cálculo), **Input error** (as entradas guardadas
  não puderam ser lidas), **Calculation error** (a conta recusou as entradas) e **Unknown type** (um tipo de
  análise que esta versão não conhece; ela fica intacta no arquivo). Passe o mouse sobre o estado para ver o motivo.
- **Edit** (também no botão direito sobre a análise): **Edit inputs…** (abre a janela da análise com as entradas
  dela; também com duplo clique), **Recalculate** (F5: refaz a conta dela e das que dependem dela), **Duplicate**
  (uma cópia logo abaixo, sem cálculo), **Rename…** (F2; vazio volta ao nome automático) e **Delete** (Del, com
  confirmação; recusado enquanto outra análise depender dela). F2 e Del valem com o cursor na árvore.
- **Painel Properties** (à direita): o resumo da análise selecionada — o tipo, o nome, o estado e o motivo; as
  entradas, com os nomes e as unidades da janela dela; os resultados e os avisos do último cálculo; a cadeia (de
  quais ela depende e quais dependem dela) —, os números com as casas decimais escolhidas (secção 4), e os botões **Edit inputs…** e
  **Recalculate**. Selecionada a raiz, mostra o projeto (nome, arquivo, unidades, número de análises).
- **Centro**, sempre da análise selecionada: a aba **Model** (o desenho cotado do componente de uma análise de
  erosão — secção 6), a aba **Results** (escolha a variável em **Variable**; a tabela mostra os valores,
  selecionáveis para copiar) e a aba **Charts** (os gráficos de uma análise de erosão — secção 7).
- **Painel Messages** (embaixo): uma lista só com tudo o que o programa diz — o registro (aberto, salvo,
  calculado…), os avisos de cada cálculo (cada um uma vez) e os erros (de entrada, de cálculo, de arquivo) —, cada
  linha com a hora, a gravidade (**Info**, **Warning**, **Error**), a análise de origem e o texto. **Show** filtra
  pela gravidade; **Copy** copia as linhas mostradas; **Export…** grava-as num arquivo de texto; **Clear** limpa.
  Clicar numa linha que tem origem seleciona a análise na árvore. As mensagens valem na sessão (não vão ao projeto).
  As colunas **Time**, **Severity** e **Source** ficam na largura do texto mais largo; arraste a divisa no cabeçalho
  para mudar a largura de uma delas (ela fica como você deixou), e dê duplo clique na divisa para voltar à largura
  do texto. Ao trocar a língua em **View → Language**, as linhas já escritas também mudam de língua (só a mensagem
  de erro que vem do sistema operacional fica como veio).
- **Barra de estado**: o projeto aberto e o sistema de unidades.
- A janela, os painéis e a posição deles voltam como ficaram na última vez.

## 2. As janelas de diálogo

Toda janela de diálogo abre inteira na tela, com **OK** e **Cancel** fixos no pé; se a tela for pequena, o
conteúdo rola por dentro. Cada aba rola sozinha. A janela não muda de tamanho sozinha: só você a aumenta,
diminui ou maximiza. A janela **Erosion calculation** abre grande, com cerca de 57 % da largura e 78 % da altura
da tela (ou maior, se o conteúdo pedir), sem passar da proporção 1459 : 1091 (largura : altura): numa área de
tela muito larga — dois monitores que o sistema entrega como uma tela só — ela não nasce esticada. As caixas de
escolha mostram sempre o item mais longo da lista inteiro, em qualquer língua.

## 3. O arquivo do projeto

O projeto salva-se em JSON (UTF-8), com a extensão `.json` (digitado só o nome no **Save As**, a extensão entra
sozinha). A gravação é segura: o programa escreve primeiro numa cópia temporária na mesma pasta e só então troca o
arquivo; se algo falhar (disco cheio, pasta sem permissão), aparece a mensagem de erro e o arquivo anterior fica
como estava. **New**, **Open** e fechar o programa perguntam antes de perder alterações não salvas: **Save**
(salva e segue; se você desistir do Save As, nada muda), **Discard** (segue sem salvar) ou **Cancel** (volta).

Ao abrir, um arquivo que não é um projeto que esta versão lê é recusado com o motivo (formato mais novo, JSON
inválido com linha e coluna, chave repetida, NaN ou infinito, texto que não é UTF-8) — nada é lido pela metade e o
projeto aberto continua o mesmo; o erro aparece também no painel **Messages**. As análises vão no arquivo com as
entradas, o nome e as dependências — os resultados não: ao abrir, cada análise volta **Not calculated** e
**Recalculate** refaz a conta. Uma análise cujas entradas não podem ser lidas, ou de um tipo que esta versão não
conhece, aparece na árvore com o motivo, o painel **Messages** avisa, e ela fica intacta no arquivo. O arquivo
de uma versão anterior (formato 1, com um caso de erosão só) abre normalmente: o caso vira a primeira análise, o
**Messages** avisa, e o arquivo no disco só muda (para o formato 2) quando você salvar — e então não abre mais nas
versões anteriores. Os **Open** e **Save As** começam na pasta do último projeto. Um projeto passado na
linha de comando (`python -m gui.main caminho\do\projeto.json`) abre direto.

## 4. A língua

**View → Language**: English, Português ou Español. A tela inteira troca na hora (menus, painéis, a janela de
erosão aberta depois) e a escolha volta na próxima abertura. Na primeira abertura, a tela está em inglês.

**View → Decimal places**: de 0 a 10 casas (3 na primeira abertura) ou **All digits (exact value)**. Vale para todo
número que a tela escreve — as tabelas das janelas e da aba Results, o Properties, o Messages, a legenda e as cotas
dos desenhos, os textos abaixo das tabelas e dos gráficos. Um número menor que a última casa (com 3 casas, abaixo
de 0.001) sai em notação científica, por exemplo 1.234e-05. O valor EXATO não se perde: passe o mouse sobre o
número (a dica), ou selecione e copie (Ctrl+C, ou o botão direito → **Copy exact value**); o **Copy** e o
**Export…** do Messages também levam o exato. As contas e o arquivo do projeto guardam o número inteiro; as caixas
onde você digita as entradas ficam como estão. O ponto decimal é sempre o ponto, nas três línguas. Uma janela já
aberta fica com as casas de quando abriu. A escolha volta na próxima abertura.

## 5. O cálculo de erosão (Tools → New erosion analysis…)

As contas seguem a DNV-RP-O501 (DNV, 2015, emendada em 2021). A janela tem quatro abas (os nomes abaixo em inglês):

- **Component**: o componente (Smooth straight pipe, Welded joint — flow-facing side, Welded joint — downstream
  side, Pipe bend, Blinded tee, Reducer, Intrusive erosion probe, Flexible pipe (interlock carcass), Choke
  gallery), o material do alvo, o agente
  erosivo, o arranjo da tubulação (o fator de geometria) e a geometria do componente escolhido — só os campos
  que ele usa aparecem.
- **Fluid**: o modo — velocidades superficiais, vazões mássicas, ou o modelo black oil — e as propriedades. As
  propriedades de uma fase ausente podem ficar desmarcadas (a marca **given**); faltando a de uma fase presente,
  o cálculo diz qual falta.
- **Sand**: o tamanho e a densidade da partícula (desmarcada, vale a do agente) e a carga de areia (kg/s, g/s,
  ton/ano, ppm em massa ou ppm em volume); a massa total de areia, se marcada, dá a perda acumulada.
- **Results**: o botão **Calculate**. A tabela mostra a perda por tonelada de areia [mm/ton], a perda anual
  [mm/ano] e a acumulada [mm], e depois todos os valores intermediários com a unidade — cada número com as casas
  decimais escolhidas (secção 4) e o valor exato do cálculo na dica e no Copy. Os avisos (parâmetro fora da faixa de
  aplicação do modelo, ângulo fora da faixa de validade, precisão do modelo da galeria de choke) aparecem no painel
  **Messages** como **Warning**; a janela diz quantos são. Um dado que impede a conta (ex.: diâmetro de saída da redução
  maior que o de entrada) aparece na própria janela e no **Messages** como **Error**, e a tabela fica vazia.
- **Calculate** guarda as entradas na análise (numa análise nova, é aí que ela entra no projeto); **OK** guarda o
  caso sem calcular; **Cancel** fecha sem guardar o que não foi calculado.
- Os resultados também ficam na aba **Results** e no **Properties**, enquanto a análise estiver **Calculated**.
  Guardar com **OK** um caso diferente do calculado deixa a análise **Out of date** e limpa os resultados e os
  gráficos: eles só valem para o caso que os calculou.

## 6. A aba Model: o desenho do componente

- Mostra o componente do caso do projeto, cotado com as entradas do caso (diâmetros, raio da curva, ângulos,
  altura do cordão de solda, dimensões da galeria de choke), sem precisar calcular. Sem caso, a aba diz como
  criar um.
- Os itens cotados estão em escala; os sem cota (comprimentos retos, por exemplo) são esquemáticos — a nota no
  pé da aba diz isso e o que cada desenho supõe (ex.: a curva é desenhada com 90° de deflexão, que o modelo da
  curva não usa; a galeria de choke é vista de cima).
- O ponto vermelho e as linhas vermelhas marcam onde a erosão é calculada (o ponto de impacto na parede externa
  da curva e do flexível, a extremidade cega do tê, as paredes do cone da redução, o flanco do cordão de solda ou
  a zona a jusante dele, a face da sonda, a parede do corpo em volta da galeria).
- A tabela abaixo do desenho lista cada grandeza do caso com o valor completo e a unidade.
- **Fit view** ajusta o desenho à aba; a roda do mouse aproxima e afasta, e arrastar o fundo move o desenho.
  Enquanto você não aproxima nem move, o desenho se reajusta quando a janela ou os painéis mudam de tamanho; depois
  da roda, do arraste do fundo ou de uma tecla que rola a vista, o seu zoom e o ponto do meio da vista ficam até o
  **Fit view** (ou até trocar de análise ou de desenho). Arrastar um texto ou uma linha de cota não conta. O zoom
  não vai ao arquivo.
- **Export…** grava o desenho em PNG, SVG ou PDF (A4 paisagem).

## 7. A aba Charts: os gráficos

Escolha o gráfico em **Chart** e aperte **Draw**: o programa calcula o caso do projeto e desenha. Cada ponto de
uma curva é o mesmo cálculo da janela de erosão, com todos os algarismos — nada é interpolado. A caixa **Chart**
lista só os gráficos que funcionam com a análise selecionada na árvore: com uma análise de erosão (ou nenhuma), os
quatro abaixo; com uma rota, as barras por componente e os ensaios de validação (secção 9); com um riser, os seus
dois, os três de caso e os ensaios de validação (secção 10).

- **Sensitivity to one input**: escolha a entrada em **Input varied** (as do escoamento no modo escolhido —
  velocidades superficiais, vazões mássicas ou as do black oil —, o tamanho da partícula, a carga de areia e a
  geometria do componente; só as que o caso usa), a saída em **Result plotted** (perda por
  tonelada, anual ou acumulada), a faixa em **From** e **To** (de início, de 0.25× a 2× o valor do caso) e o
  **Number of points**. O ponto de operação (o valor do caso) aparece marcado. Um valor que o cálculo recusa fica
  como lacuna na curva, e o gráfico diz quantos foram recusados e por quê.
- **Accumulated loss and life**: a perda acumulada E(t) = E_L,y·t até o **Time span**, a linha da **Erosion
  allowance** e o tempo de vida até consumi-la (vida = espessura admissível / E_L,y). A espessura admissível e o
  horizonte são dados do seu projeto (de início, 3.0 mm e 25 anos). Se a vida passa do horizonte, o gráfico diz.
- **Impact angle function F(α)**: a função do ângulo de impacto do material do alvo (dúctil ou frágil), de 0° a
  90°, com o α do caso marcado. Os componentes cujo modelo não usa F(α) (tubo reto, tê cego, solda a jusante)
  dizem isso no lugar do gráfico.
- **Validation tests**: o programa contra os ensaios medidos que validam a referência de cálculo (17 ensaios:
  curvas com gás, com ar e com gás e líquido, e a sonda intrusiva). Não usa o caso do projeto: desenha mesmo sem
  caso. Eixo horizontal: a taxa medida (a profundidade de erosão dividida pela massa de areia do ensaio, exata);
  eixo vertical: a taxa calculada pelo programa (círculos) e o cálculo que a referência imprime (quadrados
  vazados), em mm/ton, escala log-log, com a reta da igualdade e as do fator 2. O texto embaixo diz quantos
  ensaios ficam dentro do fator 2 e, para cada um, o programa, o medido e a razão (o exato na dica); os
  ensaios fora do fator 2 vêm marcados.
- A barra do gráfico volta a vista, aproxima, move e **exporta** em PNG, SVG ou PDF.
- Os controles que você muda (a entrada variada, a saída, a faixa, o número de pontos, a espessura admissível e o
  horizonte) ficam guardados com a análise selecionada e vão ao arquivo do projeto (o * do título mostra que há o
  que salvar): voltam ao selecionar a análise, depois de recalcular e ao abrir o projeto. Cada análise tem os seus;
  uma análise sem nada guardado abre com os valores iniciais. Um valor guardado que não vale mais para o caso (a
  entrada que o componente não tem, a faixa fora da caixa) volta ao inicial. O gráfico escolhido em **Chart** não
  se guarda: ele segue a seleção.

## 8. A abertura mínima de choke (Tools → New minimum choke opening analysis…)

Uma orientação de exemplo para chokes de gaiola: a abertura mínima recomendada, em % do Cv máximo da gaiola, pela
carga de areia e pela velocidade de estrangulamento. Cada cálculo é uma análise do projeto, como a de erosão.

- **Pressures and mixture densities**: a pressão a montante P1 e a jusante P2 [bara] e as densidades da mistura a
  montante e a jusante [kg/m³]. P1 menor que P2 é recusado na própria janela.
- **Sand load**: a unidade (g/s, kg/s ou ton/ano) e a carga. A tabela é lida em g/s: a carga em outra unidade é
  convertida exatamente (0.1 g/s = 3.1536 ton/ano).
- **Calculate** mostra a velocidade de estrangulamento V_c = (4·(P1 − P2)/(ρ1,m + ρ2,m))^0.5 [m/s], a carga em g/s
  e a abertura mínima (o exato na dica e no Copy), e a faixa de operação recomendada («X % a 100 % do Cv máximo»).
  A tabela de orientação, embaixo, destaca a célula usada. Cada faixa da tabela inclui o limite inferior e exclui
  o superior; um valor sobre o limite recebe a abertura maior. Acima de 400 m/s a tabela não dá abertura.
- O aviso de que a orientação é um exemplo (ajuste às recomendações do fabricante do choke) vai ao painel
  **Messages**. **Calculate** e **OK** guardam as entradas na análise (e no arquivo, ao salvar); **Edit inputs…**
  reabre a janela com elas; **Cancel** fecha sem guardar o que não foi calculado. O resultado aparece também na aba
  **Results** e no **Properties**.
- A aba **Model**, com a análise selecionada: na caixa ao lado do título, **Schematic cut** (o corte de um choke de
  gaiola em ângulo) ou **3D view** (o mesmo, com o corpo e a gaiola cortados). É um ESQUEMA, sem escala e sem cota:
  a análise não tem as dimensões do choke; a posição do obturador é ilustrativa e não mostra a abertura. A legenda
  traz as entradas e, depois do **Calculate**, a V_c, a carga em g/s e a abertura mínima.
- A aba **Charts**: **Choke: minimum opening against V_c** (os degraus da linha da tabela que vale para a carga do
  caso, a faixa recomendada e o ponto de operação; o círculo cheio diz que a ponta pertence à faixa, o vazado que não;
  acima de 400 m/s, a V_c do caso tracejada) e **Choke: V_c against the pressure drop** (a equação com ρ1,m, ρ2,m e
  P1 do caso fixos e P2 de P1 a zero; o texto diz a queda em que a V_c chega a 50, 100, 200 e 400 m/s). Numa linha
  real ρ2,m muda com P2: a curva é a equação com os números do caso, não um modelo do escoamento. A validação também
  aparece na lista.

## 9. A rota (Tools → New route analysis…)

A linha de produção ou a anular, nó a nó, com a perda anual de cada componente no caminho. Cada rota é uma análise
do projeto e depende de UMA análise de erosão (a **base**): a rota aparece na árvore debaixo dela.

- **Line**: a linha de produção ou a anular (o nome da análise diz qual). **Base erosion analysis**: a análise de
  erosão de onde vêm, iguais para todo componente da linha, o diâmetro interno, o escoamento, a areia, o material,
  o arranjo do impacto e a geometria da solda, da sonda e da redução. O componente da própria base não entra. A
  carcaça flexível e a galeria de choke não servem de base. Sem análise de erosão no projeto, a janela diz como
  criar uma.
- **Nodes**: x para o leste, y para o norte, z para cima, em metros; o escoamento vai do primeiro nó ao último.
  Entre dois nós há um tubo reto. Em cada nó, o **Component on the node**: curva ou tê cego num nó interno onde a
  direção muda (a curva pede o **R** em diâmetros do tubo); solda (face ou jusante) ou sonda num nó onde a direção
  não muda; redução só no último nó; ou nenhum. Uma mudança de direção sem curva nem tê é recusada, com o ângulo na
  mensagem (mesmo um quase reto: corrija a coordenada). Os números só com ponto decimal, sem separador de milhar.
  **Add node**, **Insert node** (acima do selecionado), **Remove node**. **Reverse flow** inverte a ordem dos nós:
  a entrada vira a saída; as coordenadas, o componente e o R de cada nó vão juntos, como digitados.
- **Import CSV…**: um arquivo com o cabeçalho `x, y, z, component, r` (em qualquer ordem; `component` ou
  `componente`), separado por `;`, tabulação ou `,`, e o componente pela chave: `curva`, `te_cego`,
  `solda_face`, `solda_jusante`, `sonda`, `reducao` (vazio = nenhum). A linha errada é dita pelo número.
- **Calculate** calcula cada componente pelo mesmo cálculo da janela de erosão, com todos os algarismos: o tubo
  reto de cada trecho e o componente de cada nó. A tabela mostra a perda por tonelada e a anual de cada item; o
  texto embaixo diz o item de maior perda anual (ou que tudo é zero, se a base não tem areia). Os avisos vão ao
  **Messages**. **OK** guarda; **Edit inputs…** reabre; **Recalculate** calcula antes a base, se ela não estiver
  calculada.
- O modelo da curva usa só o raio R: a deflexão de cada nó aparece (em graus), mas não entra no cálculo. Uma linha
  usa um estado de escoamento só (o da base): sem hidráulica ao longo da rota; para pressão e velocidade que mudam,
  divida a linha em rotas, cada uma com a sua base.
- **Model**: o isométrico da rota (os eixos horizontais a 30°: o tamanho no papel não é o verdadeiro; cada cota
  L é o comprimento 3D verdadeiro do tubo), os nós numerados (o primeiro como «1 (inlet)», o último como
  «N (outlet)»), uma seta do escoamento no começo do primeiro tubo e outra no fim do último, os eixos de referência,
  e cada componente na cor da sua perda anual, do azul (a menor) ao vermelho (a maior) desta rota. A legenda traz o
  comprimento total, a deflexão de cada nó interno e a perda anual de cada item (com mais de 8 linhas, ela rola).
  **Export…** como nos outros desenhos.
- **A vista 3D da rota**: na caixa ao lado do título, **3D view**. A rota em escala verdadeira, com o tubo no
  diâmetro interno D da base, cada componente na cor da sua perda (as mesmas cores do isométrico). Arraste com o
  botão esquerdo para girar; Ctrl + arrastar, ou arrastar com o botão do meio, para mover; a roda aproxima e afasta.
  **Fit view** volta à rota inteira, vista da mesma direção do isométrico; enquanto você não gira, move nem aproxima,
  a vista se reajusta sozinha quando a janela ou os painéis mudam de tamanho. Cada curva é o arco de raio R·D tangente
  aos dois tubos (o nó é onde as linhas de centro deles se cruzam); uma curva que não cabe com o seu R entre os
  vizinhos é desenhada como canto e a nota diz os nós (a conta usa o R como foi dado). A solda e a sonda são um colar
  em volta do tubo, o tê cego ganha o lado fechado e a redução é um cone até D2, todos de tamanho esquemático. Numa
  rota longa o tubo é fino demais para se ver de longe: a linha de centro, na mesma cor, fica sempre à vista. A
  legenda é a do isométrico, mais o diâmetro desenhado. **Export…** grava a imagem em PNG. A escolha (isométrico ou
  3D) fica para as próximas rotas que você selecionar. Num computador sem OpenGL, a vista diz isso no lugar da
  imagem.
- O arranjo do desenho da rota: arraste com o mouse o número de um nó, o nome de um eixo ou o texto de uma cota; ele
  fica preso ao seu ponto por uma linha tracejada. A linha de uma cota arrasta-se só na perpendicular ao tubo, e as
  linhas de chamada seguem presas às pontas do tubo. Os nós não se arrastam (as coordenadas mudam-se na tabela). Um
  clique sem arrastar não muda nada. O arranjo vai com o projeto ao salvar (o título ganha o `*`), sem mudar
  entrada nem cálculo: a análise segue **Calculated**. Ele fica igual ao trocar de língua. **Reset layout** volta ao
  desenho automático. Arrastar o fundo move a vista.
- **Results**: uma linha por item, na ordem do escoamento. **Charts**: **Route: loss per component**, as barras
  da perda anual com as mesmas cores, o item de maior perda com a borda grossa e os números exatos embaixo.
- **Properties**: a linha, a base, o número de nós e cada nó (as coordenadas, o componente, o R); o resumo e a
  perda anual de cada nó e de cada tubo.

## 10. O riser flexível (Tools → New flexible riser analysis…)

O riser de duto flexível ao longo do comprimento: o perfil, o raio de curvatura de cada ponto e, por escolha, a
perda anual de cada ponto. Cada riser é uma análise do projeto e depende de UMA análise de erosão de **duto
flexível** (a **base**), debaixo da qual aparece na árvore. Da base vêm o menor diâmetro interno da carcaça D, o
menor raio de curvatura em operação de projeto (MBR), o escoamento, a areia, o fator da carcaça e a espessura da
fita. Uma análise de erosão de outro componente não serve de base; sem nenhuma de flexível, a janela diz como criar.

- **Profile source**: **Points** ou **Static catenary**.
  - **Points**: x e y horizontais, z para cima, em metros, do topo para o fundo, pelo menos 3, dois seguidos
    nunca iguais. O raio em cada ponto interno é o do círculo que passa por ele e pelos dois vizinhos; o primeiro e o
    último não têm raio; num trecho reto o raio é infinito (∞). **Import CSV…**: o cabeçalho `x, y, z` em qualquer
    ordem, separado por `;`, tabulação ou `,`; outra coluna recusa o arquivo.
  - **Static catenary**: a altura do topo acima do fundo **h**, o ângulo do topo com a vertical **θ** (entre 0° e
    90°) e o espaçamento **Δs** dos pontos ao longo do riser. O riser chega ao fundo plano tangente a ele no ponto de
    toque (TDP); o parâmetro a = h·sen θ/(1 − sen θ) é o menor raio, no TDP, e o raio em cada ponto é o exato da
    catenária. Ela não tem rigidez à flexão, corrente, movimento da unidade nem dinâmica: é um perfil de referência.
  - Os números só com ponto decimal, sem separador de milhar.
- **Use the local radius of the profile in the calculation**: desmarcada (o padrão), a conta usa o **MBR de projeto
  da base**, o valor conservador, a mesma no riser inteiro — o resultado é o da base, e um aviso diz se o perfil tem
  raio menor que o MBR (e onde). Marcada, cada ponto de raio finito é calculado com o seu raio, e vale o ponto de
  maior perda anual; os avisos dizem que o raio local foi escolhido (a referência pede o raio em operação, com a
  dinâmica), que a catenária é estática, se o menor raio do perfil passa do MBR (menos conservador) e quantos pontos
  passam de 50 diâmetros (fora da faixa do modelo; eles são calculados e avisados). Pontos sem raio finito não têm
  perda.
- **Cross-section (drawing only)**: as camadas de dentro para fora, cada uma com a espessura em mm que você digitar.
  Os tipos são os da especificação de dutos flexíveis não aderidos: **Carcass**, **Internal pressure sheath**,
  **Pressure armour**, **Anticollapse sheath**, **Intermediate sheath**, **Antiwear layer**, **Tensile armour**,
  **Antibuckling layer**, **Insulation**, **Outer sheath** e **Outer protective layer**. Só desenho: não entram na
  conta e nenhuma espessura é suposta. A carcaça só pode ser a primeira.
  - **Product family**: **Not given** (o padrão), **II — Rough bore pipe** ou **III — Rough bore reinforced pipe**
    (as duas famílias de furo rugoso, as que têm carcaça). Com a tabela de camadas VAZIA, **Fill typical layers** põe
    a pilha típica da família, sem espessura (você digita): a II tem carcaça, barreira de pressão interna, duas
    armaduras de tração e capa externa; a III, a mesma com a armadura de pressão depois da barreira. As opcionais e
    as não estruturais (isolamento, antiflambagem, antidesgaste, camada externa de proteção) você acrescenta.
  - Ao **Calculate**, a pilha é conferida e os avisos vão ao **Messages** (nunca param a conta): com a família, o
    tipo da pilha típica que falta e a armadura de pressão na família II; com ou sem família, um número ímpar de
    armaduras de tração e uma camada fora da ordem de costume (ex.: a barreira por fora de uma armadura). Cada aviso
    diz os números das camadas. A família aparece no **Properties** e, quando dada, na legenda da seção.
- **Calculate**: a tabela traz cada ponto (s ao longo desde o topo, R, e E_L,y quando o raio local é o da conta); o
  texto embaixo diz a perda que vale e onde. Os avisos vão ao **Messages**.
- **Model**: a caixa ao lado do título escolhe **Profile**, **Cross-section** ou **3D view**. O perfil é a vista desenvolvida (a
  distância horizontal acumulada desde o topo × a altura z, na mesma escala), com o topo, o TDP (ou o fundo) e o
  menor raio marcados; na catenária, o fundo e as cotas h e X. Com o raio local, cada trecho na cor da perda do seu
  ponto de baixo. A seção desenha o furo D e as camadas em escala, com os nomes fora do círculo ligados à camada. Os
  textos e as linhas de cota arrastam-se como na rota; **Reset layout** volta ao automático. A **3D view** mostra os
  pontos do perfil no espaço (x, y, z), em escala verdadeira, com o tubo no diâmetro externo das camadas (ou no D da
  base, sem camadas), as cores da perda como no perfil, o topo, o TDP e o menor raio; na catenária, a grade do fundo
  no plano do TDP. Girar, mover, aproximar, **Fit view** e **Export…** como na rota.
- **Charts**: **Riser: radius of curvature along the riser** (R em escala logarítmica, a linha do MBR de projeto e o
  menor raio marcado) e **Riser: annual loss along the riser** (com o MBR, uma perda só; com o raio local, a de cada
  ponto e o que governa marcado). Troque o gráfico e aperte **Draw**. Com o riser calculado selecionado, a
  sensibilidade, a vida e o F(α) também funcionam: usam o caso que governa — o da base com o MBR de projeto, ou o do
  ponto que governa com o raio local dele no lugar do MBR —, dito na primeira linha do texto abaixo do gráfico. A
  sensibilidade ao MBR mostra então a perda contra o raio de curvatura. Com o raio local, os outros pontos não entram
  nesses três gráficos.
- **Results**: as saídas e os intermediários da conta que vale (a da base, ou a do ponto que governa) e, com o raio
  local, a perda anual de cada ponto. **Properties**: a base, a origem do perfil e os números dela, o raio da conta,
  as camadas, o resumo, o menor raio do perfil e as saídas.

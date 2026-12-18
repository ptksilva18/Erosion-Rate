# Erosion Rate — o manual do usuário

> O manual descreve o que a TELA mostra, com os nomes da tela. Cada frente que muda a tela atualiza a secção
> dela no mesmo commit de documentação. Métodos citam-se pela literatura original (o autor e o ano).

## 1. A janela principal

- **Menus**: File (New, Open, Save, Save As, Exit) · Edit · View (mostra e esconde os painéis) · Tools · Help
  (About). A barra de ferramentas repete New, Open, Save e Save As, com ícones (passe o mouse para ver o nome).
  O título da janela mostra o nome do projeto; um **\*** depois do nome quer dizer que há alterações não salvas.
- **Painel Project** (à esquerda): a árvore do projeto.
- **Painel Properties** (à direita): as propriedades do item escolhido.
- **Centro**: a aba **Model** (o desenho cotado do componente do caso — secção 6), a aba **Results** (escolha a
  variável em **Variable**; a tabela mostra os valores, selecionáveis para copiar) e a aba **Charts** (os
  gráficos — secção 7).
- **Painel Messages** (embaixo): **Warnings** (os avisos do último cálculo, cada um uma vez) e **Log**.
- **Barra de estado**: o projeto aberto e o sistema de unidades.
- A janela, os painéis e a posição deles voltam como ficaram na última vez.

## 2. As janelas de diálogo

Toda janela de diálogo abre inteira na tela, com **OK** e **Cancel** fixos no pé; se a tela for pequena, o
conteúdo rola por dentro. Cada aba rola sozinha. A janela não muda de tamanho sozinha: só você a aumenta,
diminui ou maximiza. A janela **Erosion calculation** abre grande, com cerca de 57 % da largura e 78 % da altura
da tela (ou maior, se o conteúdo pedir).

## 3. O arquivo do projeto

O projeto salva-se em JSON (UTF-8), com a extensão `.json` (digitado só o nome no **Save As**, a extensão entra
sozinha). A gravação é segura: o programa escreve primeiro numa cópia temporária na mesma pasta e só então troca o
arquivo; se algo falhar (disco cheio, pasta sem permissão), aparece a mensagem de erro e o arquivo anterior fica
como estava. **New**, **Open** e fechar o programa perguntam antes de perder alterações não salvas: **Save**
(salva e segue; se você desistir do Save As, nada muda), **Discard** (segue sem salvar) ou **Cancel** (volta).

Ao abrir, um arquivo que não é um projeto que esta versão lê é recusado com o motivo (formato mais novo, JSON
inválido com linha e coluna, chave repetida, NaN ou infinito, texto que não é UTF-8) — nada é lido pela metade e o
projeto aberto continua o mesmo. O caso de erosão calculado vai junto no arquivo e volta ao abrir (a árvore do
painel Project mostra o componente); se o caso do arquivo não puder ser lido, o painel **Log** diz o motivo e o
caso fica intacto no arquivo. Os **Open** e **Save As** começam na pasta do último projeto. Um projeto passado na
linha de comando (`python -m gui.main caminho\do\projeto.json`) abre direto.

## 4. A língua

**View → Language**: English, Português ou Español. A tela inteira troca na hora (menus, painéis, a janela de
erosão aberta depois) e a escolha volta na próxima abertura. Na primeira abertura, a tela está em inglês.

## 5. O cálculo de erosão (Tools → Erosion calculation…)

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
  [mm/ano] e a acumulada [mm], e depois todos os valores intermediários com a unidade — cada número com todos os
  algarismos do cálculo, sem arredondar. Os avisos (parâmetro fora da faixa de aplicação do modelo, ângulo fora da
  faixa de validade, precisão do modelo da galeria de choke) aparecem no painel **Messages → Warnings**; a janela
  diz quantos são. Um dado que impede a conta (ex.: diâmetro de saída da redução maior que o de entrada) aparece
  na própria janela, e a tabela fica vazia.
- **OK** guarda o caso no projeto sem calcular; **Cancel** fecha sem guardar.
- Os resultados do último cálculo também ficam na aba **Results** da janela principal. Abrir outro projeto, ou
  guardar com **OK** um caso diferente do último calculado, limpa esses resultados e os gráficos: eles só valem
  para o caso que os calculou.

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
- **Fit view** ajusta o desenho à aba; a roda do mouse aproxima e afasta, e arrastar move o desenho.
- **Export…** grava o desenho em PNG, SVG ou PDF (A4 paisagem).

## 7. A aba Charts: os gráficos

Escolha o gráfico em **Chart** e aperte **Draw**: o programa calcula o caso do projeto e desenha. Cada ponto de
uma curva é o mesmo cálculo da janela de erosão, com todos os algarismos — nada é interpolado.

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
- A barra do gráfico volta a vista, aproxima, move e **exporta** em PNG, SVG ou PDF.
- Os controles da aba ainda não são gravados no arquivo do projeto: ao abrir, voltam aos valores iniciais.

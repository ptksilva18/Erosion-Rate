# Erosion Rate — o manual do usuário

> O manual descreve o que a TELA mostra, com os nomes da tela. Cada frente que muda a tela atualiza a secção
> dela no mesmo commit de documentação. Métodos citam-se pela literatura original (o autor e o ano).

## 1. A janela principal

- **Menus**: File (New, Open, Save, Save As, Exit) · Edit · View (mostra e esconde os painéis) · Tools · Help
  (About). A barra de ferramentas repete New, Open e Save.
- **Painel Project** (à esquerda): a árvore do projeto.
- **Painel Properties** (à direita): as propriedades do item escolhido.
- **Centro**: a aba **Model** (o desenho do modelo) e a aba **Results** (escolha a variável em **Variable**; a
  tabela mostra os valores, selecionáveis para copiar).
- **Painel Messages** (embaixo): **Warnings** (os avisos do último cálculo, cada um uma vez) e **Log**.
- **Barra de estado**: o projeto aberto e o sistema de unidades.
- A janela, os painéis e a posição deles voltam como ficaram na última vez.

## 2. As janelas de diálogo

Toda janela de diálogo abre inteira na tela, com **OK** e **Cancel** fixos no pé; se a tela for pequena, o
conteúdo rola por dentro. Cada aba rola sozinha. A janela não muda de tamanho sozinha: só você a aumenta,
diminui ou maximiza.

## 3. O arquivo do projeto

O projeto salva-se em JSON (UTF-8). Um projeto de uma versão mais nova do formato é recusado com a mensagem
«project format … is not supported» — nada é lido pela metade. O caso de erosão calculado vai junto no arquivo
e volta ao abrir (a árvore do painel Project mostra o componente).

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
- Os resultados do último cálculo também ficam na aba **Results** da janela principal.

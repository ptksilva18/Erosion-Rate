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
«project format … is not supported» — nada é lido pela metade.

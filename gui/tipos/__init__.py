"""As análises que entram na tela por uma DEFINIÇÃO (gui/tipos/registro.py), sem mexer na janela principal.

Cada tipo tem três peças pequenas:
  - as LINHAS (gui/tipos/linhas_<tipo>.py): as entradas e o resultado como textos e números, para o Properties, a aba
    Results e a janela da análise;
  - a JANELA (gui/dialogs/<tipo>.py), que herda a de gui/dialogs/analise.py;
  - o GRÁFICO (gui/graficos/<tipo>.py), quando o tipo tem um.
O registro junta as três e diz os textos do menu e da árvore. gui/tipos/principal.py dá à janela principal o que é igual
em todos: o menu, a escolha da base, o Calcular, o OK e as três abas.
"""

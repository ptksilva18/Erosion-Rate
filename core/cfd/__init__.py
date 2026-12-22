"""A preparação do CFD de erosão (a análise «cfd», core/analises.py), sem Qt e sem programa externo: do resultado que o
programa já tem (uma rota, um riser ou um componente) ao DOMÍNIO que se vai simular.

A etapa F1 do plano (D-2026-12-22-3):
  linha_centro.py — as peças exatas da linha de centro (a reta, o arco de círculo, a catenária) pelo comprimento de arco
  biarcos.py      — a linha pelos pontos do riser: os círculos pelos três pontos, unidos na tangente
  tracado.py      — a linha de centro de cada base, com os componentes no lugar
  alvo.py         — o registro dos pontos quentes, em ordem de perda anual
  comprimentos.py — o comprimento a montante e a jusante, cada termo com a origem dele
  recorte.py      — o corte em volta do ponto quente, com os componentes reais dentro
  caso_cfd.py     — as entradas da análise (a leitura estrita)
  dominio.py      — a conta: a base, o registro, o alvo, os comprimentos e o corte
  desenho.py      — os desenhos 2D; cena.py — a vista 3D
"""

"""AS CAMADAS DE UM DUTO FLEXÍVEL por dentro: o que cada uma é além do tipo e da espessura (core/geometria/riser.py). Tudo é do usuário ou do
fabricante; nada tem valor sugerido.

    dados.py        o que se guarda de cada uma, por forma: a tira da carcaça, a capa extrudada, os fios, os perfis e as fitas
    helice.py       o ângulo, o avanço e o vão de quem se enrola
    tira.py         o perfil da tira da carcaça, a de fora e a que o fluido molha
    medidas.py      as contas de cada camada no diâmetro dela, e as recusas
    conferencia.py  os avisos entre as camadas

Nenhuma entra na conta da erosão pela fórmula. A carcaça é a parede da malha do CFD quando o usuário pede (core/cfd/carcaca/).
"""

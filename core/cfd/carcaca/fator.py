"""O FATOR DE GEOMETRIA DA CARCAÇA que o CFD dá. A análise de erosão de um duto flexível é a do modelo de curva vezes um fator de geometria, de pelo menos 2,
pela borda da tira que recebe a areia (core/dnv/componentes/flexivel.py, 4.11). Com a carcaça exata na malha a borda está lá, e o que faz o papel dele é

    GF_CFD = E_CFD/(E_modelo/GF)

com E_CFD a maior erosão nas tiras do alvo, E_modelo a da análise de erosão e GF o fator que ela usa. Ele depende do disco em que a erosão se mede: o que se
compara com o modelo de curva é o do tamanho do duto (core/cfd/carcaca/disco_do_duto.py), e o da tira, menor, mostra a borda. Ele leva também a diferença
entre o CFD e o modelo de curva num furo liso, que se vê com outra análise de CFD do mesmo duto sem a carcaça exata.
"""
from __future__ import annotations

from core.dnv.caso import Caso


def sem_ele(caso: Caso, do_modelo: float) -> float:
    """A erosão do modelo de curva, na unidade de `do_modelo`."""
    return do_modelo / caso.gf_carcaca


def do_cfd(caso: Caso, maior: float, do_modelo: float) -> float:
    """`maior` e `do_modelo` na mesma unidade."""
    return maior / sem_ele(caso, do_modelo)

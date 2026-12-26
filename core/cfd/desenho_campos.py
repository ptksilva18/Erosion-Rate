"""OS CAMPOS do escoamento calculado na aba Model: a velocidade e a pressão no corte pelo eixo e a velocidade na seção do meio do alvo, um quadrilátero por
célula (core/cfd/papel_campo.py).

O QUE CADA COR DIZ. Com as cores suaves (core/geometria/suave.py) o valor do quadrilátero é o do meio dele, e a velocidade na parede é zero, a condição do
solver nela; sem elas, o quadrilátero tem uma cor só. A escala vai do menor ao maior valor do que está no papel, ou é a que o usuário escolheu; a legenda diz o
menor e o maior do papel.
"""
from __future__ import annotations

import numpy as np

from core.cfd import papel_campo
from core.cfd.dominio import ResultadoCFD
from core.cfd.papel_campo import Papel
from core.cfd.resultado_escoamento import CamposDaMalha
from core.geometria.exibicao import Exibicao
from core.geometria.primitivas import Desenho

VELOCIDADE, PRESSAO = "velocidade", "pressao"
# o campo → (a chave do nome dele, a unidade)
NOMES = {VELOCIDADE: ("des.leg.cfd.velocidade", "m/s"), PRESSAO: ("des.leg.cfd.pressao", "Pa")}
NA_PAREDE = {VELOCIDADE: 0.0, PRESSAO: None}     # o que se sabe do campo nela


def desenhar_corte(res: ResultadoCFD, campos: CamposDaMalha, campo: str, exibicao: Exibicao = Exibicao()) -> Desenho:
    """`campo`: VELOCIDADE ou PRESSAO."""
    papel = papel_campo.do_corte(res)
    des = _desenhar(papel, campos.velocidade if campo == VELOCIDADE else campos.pressao, campo, exibicao)
    des.anotar("des.leg.cfd.desenhado", papel.desenhado, "m", "malha")
    return des


def desenhar_secao(res: ResultadoCFD, campos: CamposDaMalha, exibicao: Exibicao = Exibicao()) -> Desenho:
    """A velocidade."""
    return _desenhar(papel_campo.da_secao(res), campos.velocidade, VELOCIDADE, exibicao)


def _desenhar(papel: Papel, por_tubo: list[np.ndarray], campo: str, exibicao: Exibicao) -> Desenho:
    mapa = papel.faces.mapa(papel.pegar(por_tubo).mean(axis=1), exibicao, NA_PAREDE[campo])
    des = papel.desenhar(mapa, *NOMES[campo])
    des.notas += ["des.nota.cfd_pressao"] if campo == PRESSAO else []
    des.notas += exibicao.notas(mapa.faixa, campo == VELOCIDADE, cortadas=papel.faces.corte is not None)
    return des

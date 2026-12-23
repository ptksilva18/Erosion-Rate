"""OS CAMPOS do escoamento na parede, em 3D, na aba Model: a tensão, a pressão ou o y⁺ de cada face da parede do tubo, com a cor dela e
sem alisar. É a cena da malha (core/cfd/cena_malha.py) com os valores no lugar das linhas: a mesma parte do tubo, com o mesmo foco
no alvo.
"""
from __future__ import annotations

import numpy as np

from core.cfd import cena_malha, janela_malha, secao_malha
from core.cfd.dominio import ResultadoCFD
from core.cfd.faces_parede import NaParede
from core.cfd.resultado_escoamento import CamposDaMalha
from core.geometria import grade3d
from core.geometria.cena3d import Cena3D, Escala3D

TENSAO, PRESSAO, Y_MAIS = "tensao", "pressao", "y_mais"
# o campo → (a chave do nome dele, a unidade)
NOMES = {TENSAO: ("des.leg.cfd.tensao", "Pa"), PRESSAO: ("des.leg.cfd.pressao_parede", "Pa"),
         Y_MAIS: ("des.leg.cfd.y_calculado", "")}


def da_parede(campos: CamposDaMalha, campo: str) -> NaParede | None:
    """None quando o escoamento não tem esse campo: o y⁺ no laminar."""
    return {TENSAO: campos.tensao, PRESSAO: campos.pressao_parede, Y_MAIS: campos.y_mais}[campo]


def cena_campo(res: ResultadoCFD, campos: CamposDaMalha, campo: str, maximo: int = cena_malha.FACES_DESENHO) -> Cena3D:
    malha, valores = res.malha, da_parede(campos, campo)
    janela = janela_malha.em_volta_do_alvo(malha, max(1, maximo // malha.secao.n_volta))
    cena = Cena3D("cfd_campo", res.caso.d)
    faces, mostrados = secao_malha.quadrilateros(malha.secao), []
    for t, a, b in [*janela.trechos(), *((c, 0, malha.tubos[c].n_ao_longo) for c in janela.cegas())]:
        tubo = malha.tubos[t]
        partes = [(grade3d.tubo(tubo.secoes(slice(a, b + 1), aneis=1), None), valores.lados[t][a:b].reshape(-1))]
        if tubo.cego:
            partes.append((grade3d.de_quadrilateros(tubo.secoes(slice(-1, None))[0], faces, None), valores.fundos[t]))
        for grade, na_parte in partes:
            cena.grades.append(grade3d.com_valores(grade, na_parte))
            mostrados.append(na_parte)
    todos = np.concatenate(mostrados)
    cena.escala = Escala3D(float(todos.min()), float(todos.max()), *NOMES[campo])
    cena_malha.por_o_resto(cena, res, janela)
    cena.notas.insert(0, ("des3d.nota.cfd_campo", ()))
    if campo == PRESSAO:
        cena.notas.append(("des.nota.cfd_pressao", ()))
    return cena

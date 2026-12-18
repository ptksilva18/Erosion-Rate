"""O despacho do desenho: do Caso ao Desenho do componente escolhido, com as MESMAS entradas que o executor passa
ao modelo (core/dnv/executor.py). Não roda a conta: o desenho existe antes do cálculo (ao abrir o projeto). As
entradas impossíveis param aqui como param na conta (ErroEntrada), pelas mesmas funções de exigência do domínio.
"""
from __future__ import annotations

from core.dnv.avisos import ErroEntrada, exigir_intervalo, exigir_nao_negativo, exigir_positivo
from core.dnv.caso import Caso
from core.geometria.componentes import choke, curva, flexivel, reducao, solda, sonda, te_cego, tubo_reto
from core.geometria.primitivas import Desenho


def _angulo(nome: str, graus: float) -> float:
    exigir_intervalo(nome, graus, 0.0, 90.0)
    return exigir_positivo(nome, graus)


def desenhar(caso: Caso) -> Desenho:
    c = caso.componente
    d = exigir_positivo("D", caso.d)
    if c == "curva":
        return curva.desenhar(d, exigir_positivo("R", caso.r))
    if c == "te_cego":
        return te_cego.desenhar(d)
    if c == "reducao":
        d2 = exigir_positivo("D2", caso.d2)
        if d2 >= d:
            raise ErroEntrada("erro.reducao_d2_maior", d1=d, d2=d2)
        return reducao.desenhar(d, d2, _angulo("alpha", caso.alfa_reducao))
    if c == "tubo_reto":
        return tubo_reto.desenhar(d)
    if c == "solda_face":
        alfa = None if caso.alfa_solda is None else _angulo("alpha", caso.alfa_solda)
        return solda.desenhar_face(d, alfa, exigir_nao_negativo("h", caso.h_solda))
    if c == "solda_jusante":
        return solda.desenhar_jusante(d, exigir_nao_negativo("h", caso.h_solda))
    if c == "sonda":
        return sonda.desenhar(d, _angulo("alpha", caso.alfa_sonda), caso.f_conservador)
    if c == "flexivel":
        return flexivel.desenhar(d, exigir_positivo("MBR", caso.mbr), caso.gf_carcaca)
    if c == "choke_galeria":
        return choke.desenhar(d, exigir_positivo("R", caso.r_galeria), exigir_positivo("D", caso.folga),
                              exigir_positivo("H", caso.h_galeria))
    raise ErroEntrada("erro.componente_desconhecido", chave=c)

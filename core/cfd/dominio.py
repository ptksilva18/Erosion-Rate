"""A conta da análise de CFD na etapa F1: da análise base calculada (uma rota, um riser ou um componente) ao domínio que se
vai simular — o traçado, o registro dos pontos quentes, o alvo, os comprimentos e o corte. Nenhum programa externo.

O estado do escoamento é o da base, um só, como em toda a rota (core/dnv/rota.py): a velocidade, a densidade e a
viscosidade da mistura no tubo de diâmetro D. A galeria de choke não serve de base: o domínio dela precisa das medidas da
gaiola, que a análise não tem.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from core.cfd import alvo as registro_alvo
from core.cfd import comprimentos, recorte, tracado
from core.cfd.alvo import L_ALVO_RETO_D, PontoQuente
from core.cfd.caso_cfd import CasoCFD
from core.cfd.comprimentos import Comprimentos
from core.cfd.recorte import Dominio
from core.cfd.tracado import Tracado
from core.dnv import agentes, executor
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.caso import Caso
from core.dnv.riser import ResultadoRiser
from core.dnv.rota import ResultadoRota

SEM_BASE = ("choke_galeria",)


@dataclass
class ResultadoCFD:
    entradas: CasoCFD
    caso: Caso                        # o da análise de erosão que está por baixo de tudo
    base: ResultadoRota | ResultadoRiser | Caso   # o que os desenhos mostram por baixo do corte
    tracado: Tracado
    registro: list[PontoQuente]
    alvo: PontoQuente
    comprimentos: Comprimentos
    dominio: Dominio
    menor_raio: float                 # o menor raio da linha de centro no alvo [m]; infinito onde ela é reta
    avisos: list[Aviso]


def _caso_e_tracado(cfd: CasoCFD, objeto: Any, resultado: Any) -> tuple[Caso, Tracado]:
    if isinstance(resultado, ResultadoRota):
        caso = resultado.itens[0].caso   # os componentes da rota dividem o fluido, a areia, o D e a geometria da base
        return caso, tracado.da_rota(resultado.rota, caso)
    if isinstance(resultado, ResultadoRiser):
        caso = resultado.caso_base
        return caso, tracado.do_riser(resultado.perfil, caso.d, cfd.sentido)
    if not isinstance(objeto, Caso):
        raise TypeError(type(objeto).__name__)
    if objeto.componente in SEM_BASE:
        raise ErroEntrada("erro.cfd.base_choke")
    reto = (cfd.l_alvo_d if cfd.l_alvo_d is not None else L_ALVO_RETO_D) * objeto.d
    return objeto, tracado.do_componente(objeto, cfd.deflexao, reto)


def pontos_quentes(cfd: CasoCFD, objeto: Any, resultado: Any) -> list[PontoQuente]:
    """Só o registro: o que a janela lista antes da conta."""
    _caso, tr = _caso_e_tracado(cfd, objeto, resultado)
    return registro_alvo.registrar(tr, objeto, resultado, cfd)


def calcular(cfd: CasoCFD, objeto: Any, resultado: Any) -> ResultadoCFD:
    """`objeto` e `resultado`: os da análise base, como ela foi calculada."""
    caso, tr = _caso_e_tracado(cfd, objeto, resultado)
    registro = registro_alvo.registrar(tr, objeto, resultado, cfd)
    ponto = registro_alvo.escolher(registro, cfd.alvo)
    esc = executor.escoamento(caso)
    c = comprimentos.calcular(cfd, d=caso.d, u=esc.u_p, rho=esc.rho_m, mu=esc.mu_m, d_p=caso.d_p_um * 1.0e-6,
                              rho_p=executor.densidade_particula(caso, agentes.agente(caso.agente)))
    isolado = not isinstance(resultado, (ResultadoRota, ResultadoRiser))
    dominio = recorte.recortar(tr, ponto, c, isolado)
    avisos = [*c.avisos, *dominio.avisos]
    if ponto.alem_da_curva is not None:
        avisos.append(Aviso("aviso.cfd.alem_da_curva", {"alfa": ponto.alem_da_curva}))
    if isinstance(resultado, ResultadoRiser) and not resultado.pontos:
        avisos.append(Aviso("aviso.cfd.raio_do_perfil", {"r": ponto.raio, "mbr": caso.mbr}))
    if dominio.l_alvo > 0.0:
        menor = dominio.linha.menor_raio(dominio.s0_alvo, dominio.s1_alvo)
    else:
        menor = dominio.linha.raio(dominio.s0_alvo)
    return ResultadoCFD(cfd, caso, caso if isolado else resultado, tr, registro, ponto, c, dominio, menor, avisos)

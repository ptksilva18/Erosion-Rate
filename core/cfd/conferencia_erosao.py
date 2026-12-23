"""O QUE SE DIZ de uma erosão gravada, comparada com a análise de agora: de que análise é o estudo de malha dela, e os avisos juntos.

A conta dos avisos está em cada um dos módulos: os das partículas e do pico em core/cfd/resultado_areia.py, os da malha em
core/cfd/estudo_malha.py. Aqui eles se juntam, na ordem em que se leem: o que falta à conta, e depois o que o número não garante.
"""
from __future__ import annotations

from core.cfd import escrita_areia, estudo_malha, resultado_areia
from core.cfd.caso_disco import CONVERGIU, EscoamentoGravado
from core.cfd.dominio import ResultadoCFD
from core.cfd.erosao_disco import ErosaoGravada
from core.dnv.avisos import Aviso


def estudo_atual(res: ResultadoCFD, gravada: ErosaoGravada) -> bool:
    return gravada.estudo is not None and gravada.estudo.impressao == estudo_malha.impressao(
        escrita_areia.impressao(res), resultado_areia.impressao(res), res.entradas)


def celula_do_grao(res: ResultadoCFD) -> float:
    """A altura da primeira célula na parede em partes do d50."""
    return res.malha.secao.h1 / (res.caso.d_p_um * 1.0e-6)


def avisos(res: ResultadoCFD, escoamento: EscoamentoGravado, gravada: ErosaoGravada) -> list[Aviso]:
    """Os de uma erosão das entradas de agora, com números."""
    saida = resultado_areia.avisos(gravada.numeros, res.entradas.areia, escoamento.fim == CONVERGIU, resultado_areia.carga(res.caso))
    if gravada.numeros.pico is not None:                 # sem erosão não há um pico que dependa da malha
        saida += estudo_malha.avisos(gravada.estudo, estudo_atual(res, gravada), estudo_malha.semelhantes(res.entradas))
    return saida

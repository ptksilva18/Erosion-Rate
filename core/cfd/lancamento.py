"""DA ANÁLISE À CONTA DAS TRAJETÓRIAS (core/cfd/trajetoria.py): a física dela, os grãos que partem e a impressão digital dos choques."""
from __future__ import annotations

import hashlib
import math

import numpy as np

from core.cfd import areia_no_fundo, digital, escrita_escoamento, gravidade, injecao_areia
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.dominio import ResultadoCFD
from core.cfd.injecao_areia import Graos
from core.cfd.ordem_celulas import Lugares
from core.cfd.trajetoria import Fisica
from core.dnv import agentes, executor
from core.dnv.caso import Caso
from core.geometria.malha3d import Ponto3

VERSAO = 4                                    # sobe quando as mesmas entradas passam a dar outros choques
TRAVESSIAS = 30.0                             # quanto se segue um grão que não sai, em tempos de travessia do domínio


def densidade(caso: Caso) -> float:
    return executor.densidade_particula(caso, agentes.agente(caso.agente))


def impressao(res: ResultadoCFD) -> str:
    """A dos choques: o escoamento, a areia e como ela anda e ricocheteia. O número de partículas fica de fora (mais delas continuam as
    mesmas), e também o que só entra depois, na conta da erosão: o material e o disco em que ela se mede."""
    caso = res.caso
    # com o permanente, a mesma impressão de antes de haver o escoamento no tempo; os quadros em que os grãos andaram, o registro os diz
    no_tempo = ("no_tempo",) if res.entradas.tempo.ligado else ()
    do_escoamento = escrita_escoamento.impressao(res)
    tudo = (densidade(caso), caso.d_p_um, res.entradas.areia.dos_choques, peso(res), *no_tempo)
    return digital.selar(hashlib.sha256(repr((VERSAO, digital.exata(do_escoamento), *tudo)).encode("ascii")).hexdigest(), VERSAO, do_escoamento, tudo)


def peso(res: ResultadoCFD) -> Ponto3:
    """A gravidade no domínio [m/s²]."""
    return gravidade.vetor(res.entradas.areia.posicao, isinstance(res.base, Caso))


def travessia(res: ResultadoCFD) -> float:
    """O tempo que o fluido leva da entrada à saída com a velocidade média [s]."""
    return res.dominio.linha.comprimento / res.fluido.u


def fisica(res: ResultadoCFD) -> Fisica:
    a, fluido = res.entradas.areia, res.fluido
    return Fisica(rho=fluido.rho, mu=fluido.mu, rho_p=densidade(res.caso), peso=peso(res),
                  turbulencia=a.turbulencia and fluido.modelo != LAMINAR, courant=a.courant, modelo=a.ricochete,
                  constantes=(a.e_normal, a.e_paralela), aspereza=math.radians(a.aspereza), u=fluido.u, idade_maxima=TRAVESSIAS * travessia(res),
                  chegada=areia_no_fundo.camada_de_chegada(res.malha))


def graos(res: ResultadoCFD, velocidade: np.ndarray, lugares: Lugares, primeiro: int, n: int) -> Graos:
    """`velocidade`: a do fluido em cada célula, na ordem do solver; `primeiro`: o termo da sequência do primeiro deles, contado de 1. ValueError
    quando não entra fluido."""
    na_entrada = lugares.em_ordem(res.malha, velocidade)[0][0]
    return injecao_areia.partir(res.malha, na_entrada, primeiro, n, res.caso.d_p_um * 1.0e-6, res.entradas.areia.espalhamento)


def maior_raio(res: ResultadoCFD) -> float:
    """O do maior grão que pode partir [m]."""
    return res.caso.d_p_um * 0.5e-6 * (1.0 + injecao_areia.MAXIMO_SIGMA * res.entradas.areia.espalhamento)

"""A conta da análise de CFD: da análise base calculada (uma rota, um riser ou um componente) ao domínio que se vai simular —
o traçado, o registro dos pontos quentes, o alvo, os comprimentos e o corte — e à malha dele, dimensionada
(core/cfd/projeto_malha.py), e ao fluido que corre nela (core/cfd/fluido.py). Nenhum programa externo: quem grava a malha é
execucao/gerar_malha.py, e quem simula, execucao/simular.py, a pedido.

Uma malha que não se faz (o domínio tem uma sonda sem o diâmetro da haste, a primeira célula não cabe) não derruba a conta, nem um fluido que não se simula
(a vazão não passa, falta a pressão de um que se comprime): o corte continua valendo, `malha` e `fluido` ficam None, `sem_malha` diz o motivo e um aviso o
repete.

O estado do escoamento é o da base, um só, como em toda a rota (core/dnv/rota.py): a velocidade, a densidade e a
viscosidade da mistura no tubo de diâmetro D. Na galeria de choke ele é a linha de entrada, e as medidas da guarnição, que a análise de erosão não tem, são
entradas da de CFD (core/cfd/caso_choke.py): sem elas não há domínio nenhum. Nela o escoamento é sempre no tempo, diga o que disser a marca das entradas: os
jatos das janelas se encontram dentro da gaiola e não param de se mexer, e um permanente deles não existe.

NUM DUTO FLEXÍVEL a malha é a do furo liso do menor diâmetro interno, com aviso, ou a da carcaça exata, quando as entradas a pedem e dão as medidas dela
(core/cfd/caso_carcaca.py). As medidas que faltam deixam a análise sem malha, com o motivo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Any

from core.cfd import alvo as registro_alvo
from core.cfd import caso_choke, caso_tempo, comprimentos, cordao, gravidade, haste, partida_compressivel, passagem, projeto_malha, recorte, tracado
from core.cfd import fluido as do_fluido
from core.cfd.alvo import L_ALVO_RETO_D, PontoQuente
from core.cfd.carcaca import no_duto
from core.cfd.caso_carcaca import FLEXIVEL
from core.cfd.caso_cfd import CasoCFD
from core.cfd.caso_choke import GALERIA
from core.cfd.comprimentos import Comprimentos
from core.cfd.cordao import SOLDAS
from core.cfd.fluido import Fluido
from core.cfd.haste import SONDA
from core.cfd.malha_bloco import Malha
from core.cfd.recorte import Dominio
from core.cfd.tracado import Tracado
from core.dnv import agentes, executor
from core.dnv.avisos import Aviso, ErroEntrada
from core.dnv.caso import Caso
from core.dnv.riser import ResultadoRiser
from core.dnv.rota import ResultadoRota

COM_PRESSAO = "black_oil"  # o modo do fluido em que a análise de erosão tem a pressão e a temperatura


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
    malha: Malha | None
    sem_malha: ErroEntrada | None     # por que `malha` é None
    fluido: Fluido | None             # o da simulação; None sem a malha
    avisos: list[Aviso]


def _caso_e_tracado(cfd: CasoCFD, objeto: Any, resultado: Any) -> tuple[Caso, Tracado]:
    if isinstance(resultado, ResultadoRota):
        caso = resultado.itens[0].caso   # os componentes da rota dividem o fluido, a areia, o D e a geometria da base
        com_solda, com_sonda = (any(no.componente in quais for no in resultado.rota.nos) for quais in (SOLDAS, (SONDA,)))
        return caso, tracado.da_rota(resultado.rota, caso, cfd.perna_cega_d,
                                     cordao.do_caso(caso, cfd.h_cordao, cfd.alfa_cordao) if com_solda else None,
                                     haste.do_caso(caso, cfd.d_haste, cfd.insercao_d, cfd.giro_haste) if com_sonda else None)
    if isinstance(resultado, ResultadoRiser):
        caso = resultado.caso_base
        return caso, tracado.do_riser(resultado.perfil, caso.d, cfd.sentido)
    if not isinstance(objeto, Caso):
        raise TypeError(type(objeto).__name__)
    reto = (cfd.l_alvo_d if cfd.l_alvo_d is not None else L_ALVO_RETO_D) * objeto.d
    return objeto, tracado.do_componente(objeto, cfd.deflexao, reto, cfd.perna_cega_d,
                                         cordao.do_caso(objeto, cfd.h_cordao, cfd.alfa_cordao)
                                         if objeto.componente in SOLDAS else None,
                                         haste.do_caso(objeto, cfd.d_haste, cfd.insercao_d, cfd.giro_haste)
                                         if objeto.componente == SONDA else None,
                                         caso_choke.do_caso(objeto, cfd.choke) if objeto.componente == GALERIA else None)


def pontos_quentes(cfd: CasoCFD, objeto: Any, resultado: Any) -> list[PontoQuente]:
    """Só o registro: o que a janela lista antes da conta."""
    _caso, tr = _caso_e_tracado(cfd, objeto, resultado)
    return registro_alvo.registrar(tr, objeto, resultado, cfd)


def calcular(cfd: CasoCFD, objeto: Any, resultado: Any) -> ResultadoCFD:
    """`objeto` e `resultado`: os da análise base, como ela foi calculada."""
    caso, tr = _caso_e_tracado(cfd, objeto, resultado)
    do_choke = any(c.choke is not None for c in tr.componentes)
    if do_choke:
        cfd = replace(cfd, tempo=replace(cfd.tempo, ligado=True))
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
    if do_choke:
        avisos.append(Aviso("aviso.cfd.choke_quebra", {}))
        if cfd.tempo.janela < caso_tempo.JANELA_DO_CHOKE:
            avisos.append(Aviso("aviso.cfd.choke_janela", {"janela": cfd.tempo.janela, "longa": caso_tempo.JANELA_DO_CHOKE}))
    if dominio.l_alvo > 0.0:
        menor = dominio.linha.menor_raio(dominio.s0_alvo, dominio.s1_alvo)
    else:
        menor = dominio.linha.raio(dominio.s0_alvo)
    malha, sem_malha, fluido = None, None, None
    try:
        exata = None
        if caso.componente == FLEXIVEL and cfd.carcaca.exata:
            do_riser = no_duto.da_base(resultado.entradas.camadas) if isinstance(resultado, ResultadoRiser) else None
            carcaca, dela = no_duto.do_caso(caso, cfd.carcaca, do_riser, dominio.s0_alvo)
            exata = carcaca, math.radians(cfd.carcaca.tamanho)
            avisos += [*dela, *no_duto.avisos(cfd.malha)]
        malha = projeto_malha.dimensionar(dominio, c, cfd.malha, rho=esc.rho_m, mu=esc.mu_m, d_p=caso.d_p_um * 1.0e-6, carcaca=exata)
        avisos += projeto_malha.avisos(malha, cfd.malha, caso.componente == FLEXIVEL and exata is None)
        raios = [(float(tubo.raios.min()), float(tubo.raios.max())) for tubo in malha.tubos]
        choke = next((c.choke.medidas for c in dominio.componentes if c.choke is not None), None)
        fluido = do_fluido.do_caso(cfd.escoamento, esc, 2.0 * min(r[0] for r in raios), 2.0 * max(r[1] for r in raios),
                                   *((caso.p_bara * do_fluido.PA_POR_BAR, caso.t_k) if caso.modo_fluido == COM_PRESSAO else (None, None)),
                                   None if choke is None else do_fluido.Janelas(choke.area_aberta, choke.d_janela))
        avisos += fluido.avisos
        if fluido.mistura is not None:
            avisos += partida_compressivel.avisos(fluido, partida_compressivel.em_linha(fluido, malha, cfd.escoamento.rugosidade), malha,
                                                  gravidade.vetor(cfd.areia.posicao, isolado))
        if cfd.tempo.ligado and cfd.tempo.courant > caso_tempo.COURANT_MAXIMO:
            avisos.append(Aviso("aviso.cfd.tempo_courant", {"courant": cfd.tempo.courant, "maximo": caso_tempo.COURANT_MAXIMO}))
        atravessa = passagem.em_du(dominio, caso.d)
        if cfd.tempo.ligado and cfd.tempo.descarte < atravessa:
            avisos.append(Aviso("aviso.cfd.tempo_comeco", {"comeco": cfd.tempo.descarte, "passagem": atravessa}))
        if cfd.tempo.ligado and cfd.tempo.janela < atravessa:
            avisos.append(Aviso("aviso.cfd.tempo_janela_curta", {"janela": cfd.tempo.janela, "passagem": atravessa, "inicio": caso_tempo.CasoTempo().janela}))
    except ErroEntrada as erro:
        # a malha de um fluido que não se simula também não fica: ela é para ele
        avisos.append(Aviso("aviso.cfd.sem_malha" if malha is None else "aviso.cfd.sem_fluido", {"motivo": erro}))
        malha, sem_malha = None, erro
    return ResultadoCFD(cfd, caso, caso if isolado else resultado, tr, registro, ponto, c, dominio, menor, malha, sem_malha,
                        fluido, avisos)

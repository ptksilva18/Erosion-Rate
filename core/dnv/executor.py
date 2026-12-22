"""O executor: do Caso ao Resultado — o fluido (secção 4.4.2), a areia (4.4.3), o GF (4.3), o material do alvo
(core/dnv/material_alvo.py), o K do agente (secção 5) e o modelo do componente (secção 4). Os avisos do fluido, da
areia, do material, da base das equações sem K (core/dnv/base_empirica.py) e do componente saem juntos e sem repetição;
os valores do escoamento e da areia entram nos intermediários.
"""
from __future__ import annotations

from core.dnv import agentes, areia, base_empirica, material_alvo
from core.dnv.avisos import Aviso, ErroEntrada, exigir_positivo
from core.dnv.caso import Caso
from core.dnv.componentes import (
    choke_galeria,
    curva,
    flexivel,
    reducao,
    solda,
    sonda,
    te_cego,
    tubo_reto,
)
from core.dnv.escoamento import black_oil, estado
from core.dnv.fator_geometria import fator_geometria
from core.dnv.limites import conferir
from core.dnv.resultado import Resultado


def escoamento(caso: Caso) -> estado.EstadoEscoamento:
    if caso.modo_fluido == "velocidades":
        return estado.por_velocidades(caso.d, caso.v_ls, caso.v_gs, caso.rho_l, caso.rho_g, caso.mu_l, caso.mu_g)
    if caso.modo_fluido == "vazoes":
        return estado.por_vazoes(caso.d, caso.m_l, caso.m_g, caso.rho_l, caso.rho_g, caso.mu_l, caso.mu_g)
    entrada = black_oil.EntradaBlackOil(
        q_o=caso.q_o, wc=caso.wc, gor=caso.gor, p_bara=caso.p_bara, t_k=caso.t_k, d=caso.d, mu_o=caso.mu_o,
        mu_w=caso.mu_w, mu_g=caso.mu_g_bo, rho_o=caso.rho_o, rho_w=caso.rho_w, mw=caso.mw, z=caso.z)
    return estado.por_black_oil(entrada)


def densidade_particula(caso: Caso, ag: agentes.Agente) -> float:
    if caso.rho_p is not None:
        return exigir_positivo("rho_p", caso.rho_p)
    if ag.rho_p is None:
        raise ErroEntrada("erro.rho_p_obrigatoria", agente=ag.chave)
    return ag.rho_p


def calcular(caso: Caso) -> Resultado:
    esc = escoamento(caso)
    mat = material_alvo.do_caso(caso) if material_alvo.conta(caso) else None
    ag = agentes.agente(caso.agente)
    k = agentes.k_efetivo(ag, mat) if mat is not None else None
    rho_p = densidade_particula(caso, ag)
    d_p = exigir_positivo("d_p", caso.d_p_um) * 1.0e-6
    m_p = areia.vazao_areia(caso.unidade_areia, caso.carga_areia, rho_p=rho_p, rho_m=esc.rho_m, q_m=esc.q_m)
    gf = fator_geometria(caso.arranjo, caso.gf_valor)
    massa = caso.massa_total_ton
    comum = dict(m_p=m_p, massa_p_ton=massa)
    c = caso.componente
    if c == "curva":
        res = curva.calcular(d=caso.d, r=caso.r, u_p=esc.u_p, rho_m=esc.rho_m, mu_m=esc.mu_m, d_p=d_p,
                             rho_p=rho_p, material=mat, k=k, gf=gf, **comum)
    elif c == "te_cego":
        res = te_cego.calcular(d=caso.d, v_m=esc.v_m, rho_m=esc.rho_m, nu_m=esc.nu_m, d_p=d_p, rho_p=rho_p,
                               material=mat, k=k, gf=gf, **comum)
    elif c == "reducao":
        res = reducao.calcular(d1=caso.d, d2=caso.d2, alfa_graus=caso.alfa_reducao, v_m1=esc.v_m, rho_m=esc.rho_m,
                               d_p=d_p, rho_p=rho_p, material=mat, k=k, gf=gf, **comum)
    elif c == "tubo_reto":
        res = tubo_reto.calcular(d=caso.d, u_p=esc.u_p, **comum)
    elif c == "solda_face":
        res = solda.face(d=caso.d, u_p=esc.u_p, rho_m=esc.rho_m, d_p=d_p, material=mat, k=k,
                         alfa_graus=caso.alfa_solda, **comum)
    elif c == "solda_jusante":
        res = solda.jusante(d=caso.d, h=caso.h_solda, u_p=esc.u_p, **comum)
    elif c == "sonda":
        res = sonda.calcular(d=caso.d, alfa_graus=caso.alfa_sonda, u_p=esc.u_p, rho_m=esc.rho_m, d_p=d_p,
                             material=mat, k=k, f_conservador=caso.f_conservador, **comum)
    elif c == "flexivel":
        res = flexivel.calcular(d_min=caso.d, mbr=caso.mbr, u_p=esc.u_p, rho_m=esc.rho_m, mu_m=esc.mu_m, d_p=d_p,
                                rho_p=rho_p, material=mat, k=k, gf=gf, gf_carcaca=caso.gf_carcaca,
                                espessura_fita_mm=caso.t_fita_mm, fracao_toleravel=caso.fracao_toleravel, **comum)
    elif c == "choke_galeria":
        res = choke_galeria.calcular(r_galeria=caso.r_galeria, folga=caso.folga, h=caso.h_galeria, q_m=esc.q_m,
                                     rho_m=esc.rho_m, mu_m=esc.mu_m, d_p=d_p, rho_p=rho_p, material=mat, k=k,
                                     gf=gf, **comum)
    else:
        raise ErroEntrada("erro.componente_desconhecido", chave=c)
    _anotar_escoamento(res, esc, m_p, k)
    avisos: list[Aviso] = list(esc.avisos) + res.avisos
    if mat is not None:
        material_alvo.anotar(res, mat)
        avisos += material_alvo.avisos(caso, mat, res)
    avisos += base_empirica.avisos(caso, ag, esc.u_p)
    avisos += conferir("ppmv", areia.ppmv_equivalente(m_p, rho_p, esc.q_m))
    if c in base_empirica.SEM_MATERIAL:
        avisos += conferir("d_p_mm", d_p * 1000.0)
    avisos += conferir("rho_p", rho_p)   # em todo modelo: o da sonda e o da face da solda não a leem e não a conferem
    res.avisos = sem_repeticao(avisos)
    return res


def _anotar_escoamento(res: Resultado, esc: estado.EstadoEscoamento, m_p: float, k: float | None) -> None:
    res.anotar("V_ls", esc.v_ls, "m/s", "4.7/4.14")
    res.anotar("V_gs", esc.v_gs, "m/s", "4.8/4.14")
    res.anotar("V_m", esc.v_m, "m/s", "4.6/4.16")
    res.anotar("rho_m", esc.rho_m, "kg/m³", "4.9/4.17")
    res.anotar("mu_m", esc.mu_m, "kg/(m·s)", "4.10/4.18")
    res.anotar("Q_m", esc.q_m, "m³/s", "4.14/4.16")
    res.anotar("m_p", m_p, "kg/s", "4.19/4.20")
    if k is not None:
        res.anotar("K", k, "(m/s)^-n", "Tab. 3-2/5-2")


def sem_repeticao(avisos: list[Aviso]) -> list[Aviso]:
    """Cada aviso UMA vez (a mesma chave com os mesmos parâmetros em repr), na ordem em que apareceu. Também a rota
    (core/dnv/rota.py) junta os avisos dos componentes por aqui."""
    vistos: set[tuple] = set()
    saida: list[Aviso] = []
    for a in avisos:
        chave = (a.chave, tuple(sorted((k, repr(v)) for k, v in a.params.items())))
        if chave not in vistos:
            vistos.add(chave)
            saida.append(a)
    return saida

"""AS VARIÁVEIS que uma equação do usuário (core/equacoes/) pode usar numa análise de CFD, e as constantes dela.

O NOME é o mesmo nas três línguas e nas duas espécies de fluido, para uma equação valer noutro projeto. O que uma análise não tem, como o k num escoamento
laminar, continua na lista com a razão: a janela diz porquê, em vez de dizer que o nome não existe.

DE QUE ESCOAMENTO. Nas células, na parede e nas bocas os valores são os do permanente gravado; nos instantes, os de cada quadro da janela do escoamento no
tempo. Uma medida que o solver faz a cada iteração (`dp`, `tau_target`) é uma curva e, no campo do permanente, o número da última iteração.

A PRESSÃO `p` é a diferença para a da saída, sem o peso da coluna de fluido, como nos desenhos (core/cfd/resultado_escoamento.py). A TENSÃO `tau_w` é a que o
fluido faz na parede. A EROSÃO está em m por kg de areia; `E_rate` é ela vezes a vazão de areia da análise de base.

O K DO MATERIAL tem a dimensão (m/s)^−n, com o n dele: K_mat*u.mag^n_mat é um número sem dimensão, qualquer que seja o material.
"""
from __future__ import annotations

import math
from dataclasses import replace
from fractions import Fraction

from core.cfd import erosao_impacto, resultado_areia
from core.cfd.caso_escoamento import LAMINAR
from core.cfd.dominio import COM_PRESSAO, ResultadoCFD
from core.cfd.gravidade import G_NORMAL
from core.cfd.numerica_compressivel import ENTALPIA
from core.dnv import agentes, executor
from core.dnv.avisos import ErroEntrada
from core.dnv.caso import KELVIN_0C
from core.equacoes import catalogo
from core.equacoes.catalogo import NO_CAMPO, NOS_PONTOS, TODOS, Catalogo, Lugar, Variavel
from core.equacoes.sintaxe import No, Nome, dentro
from core.equacoes.unidades import NENHUMA, Dimensao, dimensao

# as listas em que a janela as mostra
CAMPO, PAREDE, EROSAO, GEOMETRIA, PROCESSO, CASO = GRUPOS = ("campo", "parede", "erosao", "geometria", "processo", "caso")
# por que uma análise não tem uma variável: o fim da chave «erro.equacao.ausente_…»
SEM_TURBULENCIA, INCOMPRESSIVEL, PERMANENTE, SEM_PRESSAO, SEM_TEMPERATURA, SEM_MATERIAL = FALTAS = (
    "laminar", "incompressivel", "permanente", "sem_pressao", "sem_temperatura", "sem_material")

COMPRIMENTO, VELOCIDADE, PRESSAO, DENSIDADE, TEMPO, TEMPERATURA = (
    dimensao(m=1), dimensao(m=1, s=-1), dimensao(1, -1, -2), dimensao(1, -3), dimensao(s=1), dimensao(k=1))
VISCOSIDADE, POR_KG = dimensao(m=2, s=-1), dimensao(-1, 1)
RESIDUOS = {"res_ux": "Ux", "res_uy": "Uy", "res_uz": "Uz", "res_p": "p", "res_k": "k", "res_omega": "omega", "res_h": ENTALPIA}

_INSTANTES, _CURVAS = frozenset((Lugar.INSTANTES,)), frozenset((Lugar.ITERACOES, Lugar.TEMPO))
_NA_PAREDE, _NAS_FACES = frozenset((Lugar.PAREDE,)), frozenset((Lugar.PAREDE, Lugar.BOCAS))


def lugares(res: ResultadoCFD) -> frozenset[Lugar]:
    """Os que a análise tem: sem o escoamento no tempo não há instantes."""
    return TODOS if res.entradas.tempo.ligado else NO_CAMPO | {Lugar.ITERACOES}


def do_caso(res: ResultadoCFD) -> Catalogo:
    """`res`: com malha."""
    tem = lugares(res)
    todas = [*_do_campo(res), *_da_parede(res), *_da_geometria(), *_do_processo(res), *_das_constantes(res)]
    return catalogo.montar(replace(v, lugares=v.lugares & tem, muda=v.muda & tem) for v in todas)


def _do_campo(res: ResultadoCFD) -> list[Variavel]:
    comprime, laminar = res.fluido.mistura is not None, res.fluido.modelo == LAMINAR
    da_turbulencia = {"falta": SEM_TURBULENCIA if laminar else ""}
    do_gas = {"falta": "" if comprime else INCOMPRESSIVEL}

    def campo(nome: str, dim: Dimensao, **resto) -> Variavel:
        return Variavel(nome, dim, NOS_PONTOS, CAMPO, muda=_INSTANTES, **resto)

    return [campo("u", VELOCIDADE, vetor=True), campo("p", PRESSAO), campo("p_abs", PRESSAO, **do_gas), campo("T", TEMPERATURA, **do_gas),
            campo("rho", DENSIDADE) if comprime else Variavel("rho", DENSIDADE, TODOS, CAMPO, fixa=True),
            campo("k", dimensao(m=2, s=-2), **da_turbulencia), campo("omega", dimensao(s=-1), **da_turbulencia),
            campo("nut", VISCOSIDADE, **da_turbulencia)]


def _da_parede(res: ResultadoCFD) -> list[Variavel]:
    laminar, sem = res.fluido.modelo == LAMINAR, "" if _resposta(res) is not None else SEM_MATERIAL
    return [Variavel("tau_w", PRESSAO, _NA_PAREDE, PAREDE, vetor=True),
            Variavel("y_plus", NENHUMA, _NA_PAREDE, PAREDE, falta=SEM_TURBULENCIA if laminar else ""),
            *(Variavel(nome, dim, _NA_PAREDE, EROSAO, falta=sem)
              for nome, dim in (("E_disc", POR_KG), ("E_face", POR_KG), ("E_rate", VELOCIDADE), ("impacts", NENHUMA)))]


def _da_geometria() -> list[Variavel]:
    return [*(Variavel(eixo, COMPRIMENTO, NOS_PONTOS, GEOMETRIA) for eixo in "xyz"), Variavel("n", NENHUMA, _NAS_FACES, GEOMETRIA, vetor=True),
            Variavel("area", dimensao(m=2), _NAS_FACES, GEOMETRIA), Variavel("vol", dimensao(m=3), frozenset((Lugar.FLUIDO, Lugar.INSTANTES)), GEOMETRIA)]


def _do_processo(res: ResultadoCFD) -> list[Variavel]:
    comprime, laminar = res.fluido.mistura is not None, res.fluido.modelo == LAMINAR
    vazao = dimensao(1, s=-1) if comprime else dimensao(m=3, s=-1)
    no_tempo = {"fixa": True, "falta": "" if res.entradas.tempo.ligado else PERMANENTE}
    faltam = {"res_k": SEM_TURBULENCIA if laminar else "", "res_omega": SEM_TURBULENCIA if laminar else "", "res_h": "" if comprime else INCOMPRESSIVEL}

    def medida(nome: str, dim: Dimensao, falta: str = "") -> Variavel:
        return Variavel(nome, dim, NO_CAMPO | _CURVAS, PROCESSO, muda=_CURVAS, fixa=True, falta=falta)

    return [Variavel("iter", NENHUMA, NO_CAMPO | {Lugar.ITERACOES}, PROCESSO, muda=frozenset((Lugar.ITERACOES,)), fixa=True),
            Variavel("t", TEMPO, _INSTANTES | {Lugar.TEMPO}, PROCESSO, muda=_INSTANTES | {Lugar.TEMPO}, **no_tempo),
            Variavel("dt", TEMPO, frozenset((Lugar.TEMPO,)), PROCESSO, muda=frozenset((Lugar.TEMPO,)), **no_tempo),
            medida("dp", PRESSAO), medida("tau_target", PRESSAO), *(medida(f"u{eixo}_max", VELOCIDADE) for eixo in "xyz"),
            medida("flow_in", vazao), medida("flow_out", vazao), medida("backflow", NENHUMA), medida("p_in", PRESSAO, "" if comprime else INCOMPRESSIVEL),
            *(Variavel(nome, NENHUMA, _CURVAS, PROCESSO, muda=_CURVAS, fixa=True, falta=faltam.get(nome, "")) for nome in RESIDUOS)]


# ---- as constantes -------------------------------------------------------------------------------------------------------------------------------
def _das_constantes(res: ResultadoCFD) -> list[Variavel]:
    r = _resposta(res)
    n = Fraction(0) if r is None else Fraction(repr(r.n))
    do_material = {"falta": SEM_MATERIAL if r is None else ""}

    def fixa(nome: str, dim: Dimensao, **resto) -> Variavel:
        return Variavel(nome, dim, TODOS, CASO, fixa=True, **resto)

    return [fixa("U_m", VELOCIDADE), fixa("D", COMPRIMENTO), fixa("rho_m", DENSIDADE), fixa("mu_m", dimensao(1, -1, -1)), fixa("nu_m", VISCOSIDADE),
            fixa("Re", NENHUMA), fixa("P", PRESSAO, falta="" if res.fluido.p is not None else SEM_PRESSAO),
            fixa("T_m", TEMPERATURA, falta="" if _temperatura(res) is not None else SEM_TEMPERATURA),
            fixa("d_p", COMPRIMENTO), fixa("rho_p", DENSIDADE), fixa("m_p", dimensao(1, s=-1)),
            fixa("rho_t", DENSIDADE, **do_material), fixa("K_mat", VELOCIDADE ** -n, **do_material), fixa("n_mat", NENHUMA, exato=n, **do_material),
            fixa("g", dimensao(m=1, s=-2)), fixa("pi", NENHUMA), fixa("e", NENHUMA)]


def constantes(res: ResultadoCFD) -> dict[str, float]:
    """O valor de cada uma no SI; as que a análise não tem não vêm."""
    f, caso, r, t = res.fluido, res.caso, _resposta(res), _temperatura(res)
    valores = {"U_m": f.u, "D": f.d, "rho_m": f.rho, "mu_m": f.mu, "nu_m": f.nu, "Re": f.re, "P": f.p, "T_m": t, "d_p": caso.d_p_um * 1.0e-6,
               "rho_p": executor.densidade_particula(caso, agentes.agente(caso.agente)), "m_p": resultado_areia.vazao_de_areia(caso),
               "g": G_NORMAL, "pi": math.pi, "e": math.e}
    if r is not None:
        valores |= {"rho_t": r.rho_t, "K_mat": r.k, "n_mat": r.n}
    if f.mistura is None:
        valores["rho"] = f.rho
    return {nome: valor for nome, valor in valores.items() if valor is not None}


def do_permanente(no: No, catalogo: Catalogo) -> bool:
    """Numa análise com o escoamento no tempo, se a equação, fora de uma média no tempo, tem de sair do permanente de que ele partiu: se usa um campo, um
    valor na parede ou uma medida. A erosão, a geometria e as constantes não são dele."""
    return not catalogo["t"].falta and _do_escoamento(no, catalogo)


def _do_escoamento(no: No, catalogo: Catalogo) -> bool:
    if isinstance(no, Nome) and no.nome in catalogo:
        v = catalogo[no.nome]
        return v.grupo in (CAMPO, PAREDE, PROCESSO) and (bool(v.muda) or not v.fixa)
    return any(_do_escoamento(x, catalogo) for x in dentro(no))


def _resposta(res: ResultadoCFD) -> erosao_impacto.Resposta | None:
    """None quando o material do usuário não está inteiro: a fórmula do componente pode não o ler, e a conta da análise existir sem ele."""
    try:
        return erosao_impacto.resposta(res.caso)
    except ErroEntrada:
        return None


def _temperatura(res: ResultadoCFD) -> float | None:
    """A na entrada [K]."""
    if res.fluido.mistura is not None:
        return res.fluido.mistura.t0
    if res.entradas.escoamento.t_c is not None:
        return res.entradas.escoamento.t_c + KELVIN_0C
    return res.caso.t_k if res.caso.modo_fluido == COM_PRESSAO else None

"""UMA EQUAÇÃO QUE É UM NÚMERO SÓ (core/cfd/numero_equacao.py) e as equações de exemplo (core/cfd/variaveis/exemplos.py)."""
from __future__ import annotations

import numpy as np
import pytest

from core.cfd import numero_equacao
from core.cfd.caso_escoamento import COMPRESSIVEL, LAMINAR, CasoEscoamento
from core.cfd.caso_tempo import CasoTempo
from core.cfd.numero_equacao import SoConstantes
from core.cfd.variaveis import catalogo_cfd, exemplos
from core.equacoes import equacao
from core.equacoes.catalogo import Lugar
from core.equacoes.equacao import Conferida, Equacao
from tests import malha_casos

FLUIDO, PAREDE, BOCAS, _INSTANTES, ITERACOES, TEMPO = Lugar
NO_TEMPO = CasoTempo(ligado=True)


def _conferida(res, texto: str, unidade: str = "") -> Conferida:
    return equacao.conferir(Equacao("a", texto, unidade), catalogo_cfd.do_caso(res))


@pytest.mark.parametrize("texto, numeros, curvas", [
    ("U_m*D/nu_m", (FLUIDO,), ()), ("average(p, inlet)", (FLUIDO,), ()), ("integral(1, wall)", (FLUIDO,), ()),
    ("dp", (FLUIDO, TEMPO), (ITERACOES, TEMPO)), ("iter*dp", (FLUIDO,), (ITERACOES,)),
    ("res_p", (), (ITERACOES, TEMPO)), ("iter", (FLUIDO,), (ITERACOES,)), ("t", (), (TEMPO,)), ("dt/t", (), (TEMPO,)),
    ("time_average(dp)", (ITERACOES, TEMPO), ()), ("time_maximum(res_p)", (ITERACOES, TEMPO), ()), ("time_average(t)", (TEMPO,), ()),
    ("dp - time_average(dp)", (), (ITERACOES, TEMPO)), ("u.mag", (), ()), ("tau_w.mag", (), ()), ("u.mag*dp", (), ()),
    ("average(tau_w.mag, target)*dp", (FLUIDO,), ())])
def test_de_onde_sai_o_numero_e_a_curva(texto, numeros, curvas):
    """Com o escoamento no tempo; sem ele, não há os do tempo."""
    c = _conferida(malha_casos.isolado("curva", tempo=NO_TEMPO), texto)
    assert (numero_equacao.lugares_de(c), numero_equacao.curvas_de(c)) == (numeros, curvas)
    if TEMPO not in (*numeros[:1], *curvas[:1]):
        c = _conferida(malha_casos.isolado("curva"), texto)
        sem_tempo = tuple(tuple(x for x in lugares if x is not TEMPO) for lugares in (numeros, curvas))
        assert (numero_equacao.lugares_de(c), numero_equacao.curvas_de(c)) == sem_tempo


@pytest.mark.parametrize("texto, e", [
    ("u.mag", True), ("average(tau_w.mag, target)", True), ("dp/rho", True), ("iter", True), ("2*(y_plus + 1)", True), ("E_disc*u.mag", True),
    ("E_rate", False), ("impacts/area", False), ("x*rho*U_m", False), ("integral(1, inlet)", False), ("n_mat", False)])
def test_o_que_sai_do_permanente(texto, e):
    """Só numa análise com o escoamento no tempo há o que distinguir."""
    for caso, certo in (({"tempo": NO_TEMPO}, e), ({}, False)):
        catalogo = catalogo_cfd.do_caso(malha_casos.isolado("curva", **caso))
        assert catalogo_cfd.do_permanente(equacao.conferir(Equacao("a", texto), catalogo).arvore, catalogo) is certo


def test_a_media_e_a_dos_que_contam():
    valores, pesos = np.array([np.nan, 1.0, 4.0, 10.0]), np.array([0.0, 1.0, 1.0, 2.0])
    assert numero_equacao.media(valores, pesos) == 25.0 / 4.0
    assert np.isnan(numero_equacao.media(valores, pesos[::-1])) and np.isnan(numero_equacao.media(valores, np.zeros(4)))


@pytest.mark.parametrize("caso", [{}, {"tempo": NO_TEMPO}, {"escoamento": CasoEscoamento(modelo=LAMINAR)}])
def test_cada_numero_do_processo_e_uma_curva_ou_um_numero(caso):
    """Nenhuma variável que é a mesma em todos os pontos fica sem aba que a mostre."""
    catalogo = catalogo_cfd.do_caso(malha_casos.isolado("curva", **caso))
    for v in catalogo.values():
        if v.fixa and not v.falta:
            c = equacao.conferir(Equacao("a", v.nome), catalogo)
            assert numero_equacao.lugares_de(c) or numero_equacao.curvas_de(c), v.nome


def test_so_das_constantes():
    """Uma conta só de constantes não precisa de escoamento nenhum; a integral delas numa região precisa do tamanho dela."""
    res = malha_casos.isolado("curva")
    constantes = catalogo_cfd.constantes(res)
    f = res.fluido
    c = _conferida(res, "0.5*rho_m*U_m^2", "kPa")
    assert numero_equacao.e_constante(c.arvore, constantes)
    assert numero_equacao.valor(c, SoConstantes(constantes), FLUIDO, catalogo_cfd.do_caso(res)) == pytest.approx(0.5 * f.rho * f.u ** 2 / 1000.0, rel=1.0e-15)
    # com a densidade constante, `rho` é uma delas
    assert numero_equacao.e_constante(_conferida(res, "rho*U_m").arvore, constantes)
    for texto in ("dp", "average(p)", "integral(1, wall)", "average(rho_m, inlet)", "u.x/U_m", "iter"):
        assert not numero_equacao.e_constante(_conferida(res, texto).arvore, constantes), texto


def test_a_media_no_tempo_de_uma_constante_e_ela():
    res = malha_casos.isolado("curva", tempo=NO_TEMPO)
    constantes = catalogo_cfd.constantes(res)
    c = _conferida(res, "U_m*sqrt(rho_m)/sqrt(rho)")
    assert numero_equacao.valor(c, SoConstantes(constantes), FLUIDO, catalogo_cfd.do_caso(res)) == pytest.approx(res.fluido.u, rel=1.0e-15)


# ---- os exemplos ----------------------------------------------------------------------------------------------------------------------------------
def test_os_exemplos():
    """Cada um serve a alguma análise, com um nome que cabe e não se repete em cada língua, e um só sai da lista por um motivo dela."""
    turbulento, laminar = malha_casos.isolado("curva"), malha_casos.isolado("curva", escoamento=CasoEscoamento(modelo=LAMINAR))
    no_tempo = malha_casos.isolado("curva", tempo=NO_TEMPO)
    comprime = malha_casos.isolado("curva", escoamento=CasoEscoamento(fluido=COMPRESSIVEL, p_bara=50.0, t_c=60.0))
    dos = {nome: exemplos.do_catalogo(catalogo_cfd.do_caso(res)) for nome, res in
           (("turbulento", turbulento), ("laminar", laminar), ("no_tempo", no_tempo), ("comprime", comprime))}
    todos, da_turbulencia, do_tempo = set(exemplos.EXEMPLOS), {"intensidade_da_turbulencia", "razao_de_viscosidades"}, {
        "flutuacao_da_velocidade", "desvio_da_velocidade"}
    do_gas = {"densidade_relativa"}
    assert set(dos["turbulento"]) == todos - do_tempo - do_gas and set(dos["laminar"]) == todos - do_tempo - do_gas - da_turbulencia
    assert set(dos["no_tempo"]) == todos - do_gas and set(dos["comprime"]) == todos - do_tempo
